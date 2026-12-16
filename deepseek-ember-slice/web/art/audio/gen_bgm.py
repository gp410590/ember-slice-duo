#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《元素地牢》原创 BGM 合成器  ——  2026-12-13
全部声音由 numpy 加法/FM 合成 + 程序化噪声生成，不含任何采样、不引用任何版权素材。
只依赖 numpy；导出 44.1kHz / 16bit / 立体声 WAV 母版，再交给 ffmpeg 转 Ogg Vorbis。

用法:
    python gen_bgm.py            # 全量渲染
    python gen_bgm.py bgm-f1     # 只渲染一条（调试用）
"""
import os, sys, math, wave, json, subprocess, time
import numpy as np

SR = 44100
RNG = np.random.default_rng(20261213)
OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 基础工具
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6,
        'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}


def m(name):
    """'D2' -> midi 音高序号"""
    return 12 * (int(name[-1]) + 1) + NOTE[name[:-1]]


def hz(midi):
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def tvec(n):
    return np.arange(n) / SR


def env_ad(n, atk=0.004, tau=0.25):
    t = tvec(n)
    return np.clip(t / max(atk, 1e-6), 0, 1) * np.exp(-t / max(tau, 1e-6))


def env_sus(n, atk=0.01, rel=0.06, dec=0.35, sus=0.75):
    t = tvec(n)
    a = np.clip(t / max(atk, 1e-6), 0, 1)
    d = sus + (1 - sus) * np.exp(-t / max(dec, 1e-6))
    r = np.clip((n - 1 - np.arange(n)) / max(rel * SR, 1), 0, 1)
    return a * d * r


def bp_noise(n, lo, hi, width_oct=1.0, seed=None):
    """FFT 带通噪声：用对数域高斯窗，天然无循环递归、速度快"""
    rng = RNG if seed is None else np.random.default_rng(seed)
    x = rng.standard_normal(n)
    if n < 16:
        return x * 0.0
    X = np.fft.rfft(x)
    fr = np.fft.rfftfreq(n, 1.0 / SR)
    fr[0] = 1.0
    center = math.sqrt(lo * hi)
    H = np.exp(-((np.log(fr) - math.log(center)) ** 2) / (2 * width_oct ** 2))
    H[0] = 0.0
    return np.fft.irfft(X * H, n)


def lp(x, cutoff):
    """FFT 低通（一次成型，不做递归）"""
    n = len(x)
    N = 1 << max(4, (n - 1).bit_length())
    X = np.fft.rfft(x, N)
    fr = np.fft.rfftfreq(N, 1.0 / SR)
    H = 1.0 / np.sqrt(1.0 + (fr / cutoff) ** 4)
    return np.fft.irfft(X * H, N)[:n]


def hp(x, cutoff):
    n = len(x)
    N = 1 << max(4, (n - 1).bit_length())
    X = np.fft.rfft(x, N)
    fr = np.fft.rfftfreq(N, 1.0 / SR)
    H = 1.0 - 1.0 / np.sqrt(1.0 + (fr / cutoff) ** 4)
    return np.fft.irfft(X * H, N)[:n]


# ---------------------------------------------------------------- 乐器
def kick(dur=0.42, vel=1.0, tune=1.0):
    n = int(dur * SR)
    t = tvec(n)
    f = (46 + 115 * np.exp(-t * 34)) * tune
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t * 8.0)
    click = bp_noise(n, 1800, 6000, 1.2) * np.exp(-t * 110) * 0.30
    return np.tanh((body + click) * 1.7) * vel


def tom(f0=80, dur=0.55, vel=1.0):
    n = int(dur * SR)
    t = tvec(n)
    f = f0 * (0.72 + 0.28 * np.exp(-t * 9))
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = np.sin(ph) * np.exp(-t * 5.5) + bp_noise(n, 90, 900, 1.1) * np.exp(-t * 22) * 0.35
    return np.tanh(sig * 1.5) * vel


def snare(dur=0.28, vel=1.0):
    n = int(dur * SR)
    t = tvec(n)
    nz = bp_noise(n, 900, 7000, 1.3) * np.exp(-t * 26)
    body = np.sin(2 * np.pi * 188 * t) * np.exp(-t * 30) * 0.55
    return np.tanh((nz * 1.2 + body) * 1.4) * vel


def hat(dur=0.11, vel=1.0, open_=False):
    n = int(dur * SR)
    t = tvec(n)
    nz = hp(bp_noise(n, 5000, 15000, 1.4), 5200) * np.exp(-t * (16 if open_ else 55))
    return nz * vel * 0.55


def clank(f0=200, dur=0.5, vel=1.0):
    """工业金属敲击：非谐分音 + 噪声"""
    n = int(dur * SR)
    t = tvec(n)
    sig = np.zeros(n)
    for i, r in enumerate([1.0, 1.41, 1.93, 2.71, 3.53, 4.79, 6.2]):
        sig += np.sin(2 * np.pi * f0 * r * t + i) * np.exp(-t * (5 + i * 2.4)) / (1 + i * 0.6)
    sig = sig * 0.6 + bp_noise(n, f0 * 2, 9000, 1.6) * np.exp(-t * 18) * 0.5
    return np.tanh(sig * 1.3) * vel * 0.5


def bass(f, dur, vel=1.0, nh=11, rough=2.4, sus=0.7):
    n = int(dur * SR)
    t = tvec(n)
    sig = np.zeros(n)
    for k in range(1, nh + 1):
        if f * k > 15000:
            break
        sig += np.sin(2 * np.pi * f * k * t + k * 0.6) / k ** 1.15
    sig = sig * 0.42 + np.sin(2 * np.pi * f * t) * 0.55
    # 轻微下扫，让每个音有"落"的感觉
    sig = np.tanh(sig * rough)
    return sig * env_sus(n, 0.006, min(0.05, dur * 0.25), 0.25, sus) * vel * 0.30


def saw_lead(f, dur, vel=1.0, nh=13, bright=1.0, vib=0.0):
    n = int(dur * SR)
    t = tvec(n)
    if vib:
        t = t + vib * 0.004 * np.sin(2 * np.pi * 5.2 * t)
    sig = np.zeros(n)
    for k in range(1, nh + 1):
        if f * k > 16000:
            break
        sig += np.sin(2 * np.pi * f * k * t) / k ** (1.25 / bright)
    return np.tanh(sig * 1.25) * env_sus(n, 0.012, min(0.08, dur * 0.3), 0.4, 0.6) * vel * 0.32


def pad(f, dur, vel=1.0, detune=0.006, nh=9, dark=1.6):
    n = int(dur * SR)
    t = tvec(n)
    out = np.zeros(n)
    for d in (-detune, 0.0, detune * 1.7):
        ff = f * (1 + d)
        sig = np.zeros(n)
        for k in range(1, nh + 1):
            if ff * k > 14000:
                break
            sig += np.sin(2 * np.pi * ff * k * t + k * 0.35 + d * 30) / k ** dark
        out += sig
    env = env_sus(n, min(0.9, dur * 0.22), min(1.1, dur * 0.3), 1.2, 0.85)
    return out / 3.0 * env * vel * 0.27


def choir(f, dur, vel=1.0, seed=0):
    """空灵人声感：基频 + 三个共振峰权重 + 缓慢颤音 + 气息噪声"""
    n = int(dur * SR)
    t = tvec(n)
    rng = np.random.default_rng(seed)
    vib = 1 + 0.0055 * np.sin(2 * np.pi * (4.6 + rng.random() * 0.7) * t + rng.random() * 6)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    formants = [(620, 1.0, 260), (1080, 0.62, 320), (2650, 0.28, 500)]
    sig = np.zeros(n)
    for k in range(1, 22):
        fk = f * k
        if fk > 12000:
            break
        w = 0.0
        for fc, amp, bw in formants:
            w += amp * math.exp(-((fk - fc) ** 2) / (2 * bw ** 2))
        w += 0.045
        sig += np.sin(ph * k + k * 0.4) * w / k ** 0.5
    sig = sig * 0.55 + bp_noise(n, 1800, 6000, 1.5, seed) * 0.035
    env = env_sus(n, min(1.2, dur * 0.28), min(1.4, dur * 0.35), 1.5, 0.9)
    return sig * env * vel * 0.24


def bell(f, dur, vel=1.0):
    n = int(dur * SR)
    t = tvec(n)
    mod = np.sin(2 * np.pi * f * 2.01 * t) * 2.4 * np.exp(-t * 1.6)
    sig = np.sin(2 * np.pi * f * t + mod) * np.exp(-t * 1.7)
    sig += 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3.1)
    sig += 0.18 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 5.0)
    return sig * vel * 0.30


def pluck(f, dur, vel=1.0, nh=12, bright=1.0):
    n = int(dur * SR)
    t = tvec(n)
    sig = np.zeros(n)
    for k in range(1, nh + 1):
        if f * k > 15000:
            break
        sig += np.sin(2 * np.pi * f * k * t + k * 0.9) * np.exp(-t * (2.2 + k * 3.6 / bright)) / k
    return sig * vel * 0.27


def brass(f, dur, vel=1.0):
    n = int(dur * SR)
    t = tvec(n)
    f0 = f
    f = f0 * (1 + 0.006 * np.exp(-t * 25))
    ph = 2 * np.pi * np.cumsum(f) / SR
    sig = np.zeros(n)
    for k in range(1, 16):
        if f0 * k > 15000:
            break
        sig += np.sin(ph * k) / k
    sig = np.tanh(sig * 1.9)
    return sig * env_sus(n, 0.02, min(0.12, dur * 0.4), 0.3, 0.55) * vel * 0.24


def sub_drone(f, dur, vel=1.0):
    n = int(dur * SR)
    t = tvec(n)
    sig = np.sin(2 * np.pi * f * t) * 0.8 + np.sin(2 * np.pi * f * 2 * t) * 0.12
    return sig * env_sus(n, 1.4, 2.0, 2.0, 0.9) * vel * 0.09


# ---------------------------------------------------------------- 混音台
class Mix:
    def __init__(self, seconds, tail=2.4):
        self.n = int(round(seconds * SR))
        self.tail = int(tail * SR)
        self.L = np.zeros(self.n + self.tail)
        self.R = np.zeros(self.n + self.tail)

    def add(self, sig, t, pan=0.0, gain=1.0):
        if sig is None or len(sig) == 0:
            return
        i = int(round(t * SR))
        if i >= len(self.L):
            return
        if i < 0:
            sig = sig[-i:]
            i = 0
        m = min(len(sig), len(self.L) - i)
        a = (pan + 1) * math.pi / 4
        gl, gr = math.cos(a), math.sin(a)
        self.L[i:i + m] += sig[:m] * gain * gl
        self.R[i:i + m] += sig[:m] * gain * gr

    def chord(self, notes, dur, t, pan=0.0, gain=1.0, kind='pad', **kw):
        for i, nm in enumerate(notes):
            f = hz(m(nm) if isinstance(nm, str) else nm)
            p = pan + (i - (len(notes) - 1) / 2) * 0.14
            g = gain
            self.add(kind(f, dur, **kw), t, p, g)


def make_ir(seconds=2.3, decay=0.62, seed=7):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = tvec(n)
    ir = rng.standard_normal(n) * np.exp(-t / decay)
    ir = lp(ir, 6500)
    ir[:1024] *= np.linspace(0, 1, 1024)  # 软化起音，避免"啪"
    for d, a in [(0.011, 0.5), (0.019, 0.35), (0.031, 0.26), (0.047, 0.18)]:
        k = int(d * SR)
        ir[k] += a
    ir /= np.max(np.abs(ir)) + 1e-9
    return ir


IR = make_ir()


def convolve(x, ir):
    n = len(x) + len(ir) - 1
    N = 1 << (n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)[:n]


def master_eq(x):
    """母带 EQ：低切 35Hz、低架压掉一点轰头、400Hz 与 2.5kHz 各提一点存在感"""
    n = len(x)
    N = 1 << max(4, (n - 1).bit_length())
    X = np.fft.rfft(x, N)
    fr = np.fft.rfftfreq(N, 1.0 / SR)
    fr[0] = 1e-3
    H = 1.0 / np.sqrt(1.0 + (35.0 / fr) ** 4)              # 35Hz 以下砍掉
    H *= 1.0 - 0.42 / (1.0 + (fr / 95.0) ** 2)              # 低频架 -3dB 左右
    H *= 1.0 + 0.20 * np.exp(-((np.log(fr / 420.0)) ** 2) / (2 * 0.85 ** 2))
    H *= 1.0 + 0.14 * np.exp(-((np.log(fr / 2600.0)) ** 2) / (2 * 0.8 ** 2))
    return np.fft.irfft(X * H, N)[:n]


def finish(mix, wet=0.22, cross=0.5, target_rms=0.165):
    """加混响 -> 循环卷尾 -> 归一化（无缝循环的关键：混响尾巴绕回开头）"""
    L = convolve(mix.L, IR)
    R = convolve(mix.R, IR)
    n, tail = mix.n, mix.tail
    YL = mix.L[:n].copy()
    YR = mix.R[:n].copy()
    YL += wet * L[:n]
    YR += wet * R[:n]
    for arr, src in ((YL, L), (YR, R)):
        m = min(tail, len(src) - n)
        if m > 0:
            arr[:m] += wet * src[n:n + m]
    # 轻微立体声加宽
    YL2 = YL + cross * np.roll(YR, 37)
    YR2 = YR + cross * np.roll(YL, 53)
    YL, YR = YL2, YR2
    YL = master_eq(YL)
    YR = master_eq(YR)
    peak = max(np.max(np.abs(YL)), np.max(np.abs(YR))) + 1e-9
    YL /= peak
    YR /= peak
    rms = math.sqrt(float(np.mean(YL ** 2 + YR ** 2)) + 1e-12)
    g = target_rms / max(rms, 1e-9)
    g = min(g, 0.93 / max(np.max(np.abs(YL)), np.max(np.abs(YR)), 1e-9))
    YL *= g
    YR *= g
    # 接缝收尾：把最后 30ms 平滑拉到首样本值，保证 out[-1] == out[0]，循环无爆音
    F = int(0.03 * SR)
    w = np.linspace(0, 1, F)
    w = w * w * (3 - 2 * w)
    for arr in (YL, YR):
        a0 = arr[0]
        arr[-F:] = arr[-F:] * (1 - w) + a0 * w
    return np.stack([YL, YR], axis=1)


def write_wav(path, stereo):
    data = np.clip(stereo, -1.0, 1.0)
    pcm = (data * 32767.0).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- 编曲
def song_f1():
    """F1 灰烬地牢：D 小调 96BPM，低沉打击乐 + 失真贝斯 + 灰烬噪声"""
    bpm, beat = 96, 60 / 96
    bars = 28
    bar = 4 * beat
    mix = Mix(bars * bar)
    roots = [m('D2'), m('D2'), m('A#1'), m('C2')]
    chords = [['D3', 'F3', 'A3'], ['A#2', 'D3', 'F3'],
              ['G2', 'A#2', 'D3'], ['A2', 'C#3', 'E3']]
    # 底噪：地牢风声/灰烬
    wash = bp_noise(int(bars * bar * SR), 120, 900, 1.2) * 0.05
    mix.add(wash, 0, 0.0)
    for b in range(bars):
        t0 = b * bar
        c = b % 4
        mix.add(kick(vel=1.0 if b % 8 == 0 else 0.85), t0, 0.0)
        mix.add(kick(0.36, 0.5), t0 + 2.5 * beat, -0.15)
        mix.add(kick(0.36, 0.45), t0 + 3.75 * beat, 0.2)
        mix.add(tom(78, 0.6, 0.55), t0 + 1.5 * beat, 0.1)
        mix.add(tom(64, 0.7, 0.6), t0 + 3.5 * beat, -0.2)
        for i in range(8):
            mix.add(hat(0.10, 0.30 if i % 2 else 0.18), t0 + i * 0.5 * beat, 0.4)
        if b % 4 == 3:
            for j, v in enumerate([0.35, 0.5, 0.7, 0.9]):
                mix.add(snare(0.22, v), t0 + (3 + j * 0.25) * beat, 0.0)
        # 贝斯：八分音符，第 3、4 拍走经过音
        r = roots[c]
        for i in range(8):
            p = r + (0 if i < 4 else (3 if i == 6 else 5))
            mix.add(bass(hz(p), beat * 0.46, 0.9, rough=3.2), t0 + i * 0.5 * beat, -0.05)
        # 低音持续铺底
        if b % 4 == 0:
            mix.add(sub_drone(hz(roots[c] - 12), bar * 4 * 0.98, 0.8), t0)
            for nm in chords[c]:
                mix.add(pad(hz(m(nm)), bar * 3.9, 0.5), t0, 0.0)
        # 远处钟琴动机（第 2、4 小节）
        if b % 4 == 1:
            for i, nm in enumerate(['D5', 'F5', 'A5']):
                mix.add(bell(hz(m(nm)), 1.6, 0.5 - i * 0.08), t0 + i * beat, -0.35)
        if b % 4 == 2:
            mix.add(bell(hz(m('C6')), 2.0, 0.4), t0 + 2 * beat, 0.35)
        # 金属摩擦/门轴声，稀疏
        if b % 7 == 5:
            mix.add(clank(150 + 40 * (b % 3), 0.9, 0.35), t0 + 1.75 * beat, 0.5)
    return finish(mix, wet=0.26)


def song_f2():
    """F2 熔火回廊：A 弗里几亚 128BPM，机械四踩 + 金属敲击 + 锯齿贝斯"""
    bpm, beat = 128, 60 / 128
    bars = 36
    bar = 4 * beat
    mix = Mix(bars * bar)
    roots = [m('A1'), m('A1'), m('A#1'), m('G1')]
    chords = [['A3', 'C4', 'E4'], ['A3', 'C4', 'E4'],
              ['A#3', 'D4', 'F4'], ['G3', 'B3', 'D4']]
    # 熔炉轰鸣
    roar = bp_noise(int(bars * bar * SR), 40, 220, 0.9, seed=11) * 0.09
    mix.add(roar, 0, 0.0)
    for b in range(bars):
        t0 = b * bar
        c = b % 4
        # 四踩
        for i in range(4):
            mix.add(kick(0.38, 0.95 if i % 2 == 0 else 0.8), t0 + i * beat)
        # 16 分踩镲
        for i in range(16):
            v = 0.30 if i % 4 == 0 else (0.16 if i % 2 else 0.10)
            mix.add(hat(0.075, v), t0 + i * 0.25 * beat, 0.45)
        # 军鼓 2、4
        mix.add(snare(0.24, 0.7), t0 + beat, 0.0)
        mix.add(snare(0.24, 0.8), t0 + 3 * beat, 0.0)
        # 金属敲击
        mix.add(clank(240, 0.5, 0.42), t0 + 1.5 * beat, 0.55)
        mix.add(clank(320, 0.35, 0.28), t0 + 3.25 * beat, -0.55)
        # 贝斯 16 分律动
        r = roots[c]
        pat = [0, 0, 12, 0, 0, 3, 0, 5, 0, 0, 12, 0, 7, 5, 3, 0]
        for i, iv in enumerate(pat):
            if i % 2 == 1 and i not in (5, 13):
                continue
            mix.add(bass(hz(r + iv), beat * 0.24, 0.85, rough=3.4, nh=9),
                    t0 + i * 0.25 * beat, -0.08)
        # 锯齿和弦短促切音
        if b % 2 == 0:
            for j, nm in enumerate(chords[c]):
                mix.add(saw_lead(hz(m(nm)), beat * 0.55, 0.65, nh=10),
                        t0 + j * 0.02, 0.2 - j * 0.2)
        # 主题动机（A-C-B-A，每 8 小节一次）
        if b % 8 == 4:
            for i, nm in enumerate(['A4', 'C5', 'A#4', 'A4']):
                mix.add(brass(hz(m(nm)), beat * 1.1, 0.75), t0 + i * beat, 0.1)
        if b % 8 == 7:
            for j, v in enumerate([0.4, 0.55, 0.7, 0.85, 1.0]):
                mix.add(snare(0.18, v), t0 + (3 + j * 0.2) * beat, 0.0)
    return finish(mix, wet=0.18)


def song_f3():
    """F3 以太圣殿：F# 小调调式 80BPM，空灵合唱 + 竖琴 + 钟，几乎无鼓"""
    bpm, beat = 80, 60 / 80
    bars = 24
    bar = 4 * beat
    mix = Mix(bars * bar, tail=3.2)
    chords = [['F#3', 'A3', 'C#4'], ['D3', 'F#3', 'A3', 'C#4'],
              ['A2', 'C#3', 'E3', 'B3'], ['E3', 'G#3', 'B3', 'D4']]
    mix.add(sub_drone(hz(m('F#1')), bars * bar, 0.9), 0)
    for b in range(bars):
        t0 = b * bar
        c = b % 4
        for i, nm in enumerate(chords[c]):
            mix.add(choir(hz(m(nm)), bar * 0.96, 0.8, seed=b * 7 + i), t0, -0.25 + i * 0.18)
            mix.add(pad(hz(m(nm)), bar * 0.98, 0.35, dark=1.9), t0, 0.0)
        # 竖琴式琶音：16 分
        arp = [0, 1, 2, 1, 0, 1, 2, 3, 2, 1, 0, 1, 2, 3, 2, 1]
        for i, idx in enumerate(arp):
            idx = min(idx, len(chords[c]) - 1)
            nm = m(chords[c][idx]) + 24
            mix.add(pluck(hz(nm), beat * 0.75, 0.5 if i % 4 else 0.68),
                    t0 + i * 0.25 * beat, 0.35 if i % 2 else -0.35)
        # 钟动机
        if b % 4 == 0:
            for i, nm in enumerate(['F#5', 'C#6', 'A5']):
                mix.add(bell(hz(m(nm)), 2.6, 0.45 - i * 0.06), t0 + i * 0.5 * beat, -0.4)
        if b % 4 == 2:
            mix.add(bell(hz(m('E5')), 3.0, 0.4), t0 + 2 * beat, 0.4)
        # 心跳般极轻的低鼓
        if b % 2 == 0:
            mix.add(kick(0.5, 0.35, tune=0.72), t0, 0.0)
        # 空气噪声
    air = bp_noise(int(bars * bar * SR), 1200, 6500, 1.6, seed=23) * 0.025
    mix.add(air, 0, 0.0)
    return finish(mix, wet=0.34, cross=0.7)


def song_boss1():
    """BOSS1 灰烬监工：D 小调 148BPM，双踩 + 失真riff + 铜管动机"""
    bpm, beat = 148, 60 / 148
    bars = 40
    bar = 4 * beat
    mix = Mix(bars * bar)
    roots = [m('D2'), m('D2'), m('A#1'), m('C2')]
    for b in range(bars):
        t0 = b * bar
        c = b % 4
        # 双踩
        for i in range(8):
            mix.add(kick(0.3, 0.9 if i % 2 == 0 else 0.55), t0 + i * 0.5 * beat)
        for i in range(8):
            mix.add(hat(0.07, 0.22 if i % 2 else 0.14), t0 + i * 0.5 * beat, 0.4)
        mix.add(snare(0.22, 0.8), t0 + beat, 0.0)
        mix.add(snare(0.22, 0.9), t0 + 3 * beat, 0.0)
        mix.add(tom(70, 0.5, 0.7), t0 + 2.5 * beat, -0.2)
        # riff：D D D F Eb D A#
        riff = [0, 0, 0, 3, 1, 0, 6, 5]
        r = roots[c]
        for i, iv in enumerate(riff):
            mix.add(bass(hz(r + iv - 12), beat * 0.42, 1.0, rough=4.0, nh=12),
                    t0 + i * 0.5 * beat, -0.05)
        # 铜管重音
        if b % 4 == 0:
            for j, nm in enumerate(['D4', 'F4', 'G#4', 'A4']):
                mix.add(brass(hz(m(nm)), beat * 0.9, 0.9), t0 + j * beat, 0.15)
        if b % 4 == 2:
            for j, nm in enumerate(['A#3', 'D4', 'F4']):
                mix.add(brass(hz(m(nm)), beat * 0.7, 0.7), t0 + 2 * beat + j * 0.05, -0.1)
        if b % 8 == 7:
            for j, v in enumerate([0.5, 0.65, 0.8, 0.95, 1.0, 1.0]):
                mix.add(snare(0.16, v), t0 + (2.5 + j * 0.25) * beat, 0.0)
    return finish(mix, wet=0.16, target_rms=0.175)


def song_boss2():
    """BOSS2 熔心魔像：A 弗里几亚属音 140BPM，机械节奏 + 警报 + 合唱重音"""
    bpm, beat = 140, 60 / 140
    bars = 38
    bar = 4 * beat
    mix = Mix(bars * bar)
    roots = [m('A1'), m('A1'), m('A#1'), m('A1')]
    for b in range(bars):
        t0 = b * bar
        c = b % 4
        for i in range(8):
            mix.add(kick(0.32, 0.95 if i % 2 == 0 else 0.6), t0 + i * 0.5 * beat)
        for i in range(16):
            mix.add(hat(0.06, 0.24 if i % 4 == 0 else 0.1), t0 + i * 0.25 * beat, 0.45)
        mix.add(snare(0.22, 0.85), t0 + beat, 0.0)
        mix.add(snare(0.22, 0.9), t0 + 3 * beat, 0.0)
        mix.add(clank(180, 0.45, 0.4), t0 + 1.75 * beat, -0.5)
        mix.add(clank(260, 0.4, 0.32), t0 + 3.75 * beat, 0.5)
        # 贝斯 16 分：A A Bb A
        r = roots[c]
        pat = [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 7, 6, 5]
        for i, iv in enumerate(pat):
            mix.add(bass(hz(r + iv), beat * 0.22, 0.9, rough=3.8, nh=10),
                    t0 + i * 0.25 * beat, -0.06)
        # 警报：慢速 FM 高音
        if b % 8 in (3, 7):
            n = int(beat * 2 * SR)
            t = tvec(n)
            f = hz(m('A5')) * (1 + 0.35 * np.sin(2 * np.pi * 1.4 * t) * (t < 1.1))
            mix.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(n, 0.15, 0.9) * 0.10, t0, 0.3)
        # 合唱重音
        if b % 4 == 0:
            for j, nm in enumerate(['A3', 'C#4', 'E4']):
                mix.add(brass(hz(m(nm)), beat * 1.2, 0.8), t0 + j * 0.04, 0.1 - j * 0.15)
        if b % 4 == 2:
            mix.add(tom(58, 0.7, 0.8), t0 + 2 * beat, 0.0)
            mix.add(tom(70, 0.6, 0.7), t0 + 3 * beat, 0.0)
    return finish(mix, wet=0.17, target_rms=0.18)


def song_boss3():
    """BOSS3 以太之核：F# 小调 112BPM，后半段加码的史诗两段式"""
    bpm, beat = 112, 60 / 112
    bars = 30
    bar = 4 * beat
    mix = Mix(bars * bar, tail=3.0)
    chords = [['F#3', 'A3', 'C#4'], ['D3', 'F#3', 'A3', 'C#4'],
              ['A2', 'C#3', 'E3', 'B3'], ['E3', 'G#3', 'B3', 'D4']]
    mix.add(sub_drone(hz(m('F#1')), bars * bar, 1.0), 0)
    for b in range(bars):
        t0 = b * bar
        c = b % 4
        second = b >= 15
        # 太鼓
        for i in range(4):
            v = 1.0 if i == 0 else 0.6
            mix.add(kick(0.45, v, tune=0.8), t0 + i * beat, 0.0)
        if second:
            for i in range(8):
                mix.add(kick(0.3, 0.5 if i % 2 == 0 else 0.32), t0 + (i + 0.5) * 0.5 * beat, 0.0)
            for i in range(8):
                mix.add(hat(0.08, 0.2), t0 + i * 0.5 * beat, 0.4)
        else:
            for i in range(4):
                mix.add(tom(64, 0.6, 0.35), t0 + (i + 0.5) * beat, 0.0)
        for j, nm in enumerate(chords[c]):
            mix.add(choir(hz(m(nm)), bar * 0.95, 0.85, seed=b * 3 + j), t0, -0.3 + j * 0.2)
            mix.add(pad(hz(m(nm)), bar * 0.97, 0.4, dark=1.7), t0, 0.0)
        # 弦乐固定音型
        ost = [0, 0, 12, 7, 0, 0, 12, 10]
        base = m(chords[c][0]) + 12
        for i, iv in enumerate(ost):
            mix.add(saw_lead(hz(base + iv), beat * 0.42, 0.5, nh=9, bright=0.8),
                    t0 + i * 0.5 * beat, -0.2 if i % 2 else 0.2)
        # 钟主题动机
        if b % 4 == 0:
            for i, nm in enumerate(['F#5', 'A5', 'C#6', 'E6']):
                mix.add(bell(hz(m(nm)), 2.8, 0.5 - i * 0.05), t0 + i * 0.5 * beat, 0.4)
        if b % 8 == 4:
            for j, nm in enumerate(['F#4', 'A4', 'C#5', 'E5']):
                mix.add(brass(hz(m(nm)), beat * 1.4, 0.75), t0 + j * beat, -0.15)
        if b in (14, 29):
            for j, v in enumerate([0.5, 0.6, 0.75, 0.9, 1.0, 1.0]):
                mix.add(snare(0.14, v), t0 + (2.5 + j * 0.25) * beat, 0.0)
    return finish(mix, wet=0.26, cross=0.6, target_rms=0.175)


def song_win():
    """通关号角：D 大调，9 秒"""
    beat = 60 / 128
    mix = Mix(8.6, tail=2.0)
    prog = [['D4', 'F#4', 'A4'], ['G4', 'B4', 'D5'], ['A4', 'C#5', 'E5'], ['D4', 'F#4', 'A4', 'D5']]
    for i, ch in enumerate(prog):
        t0 = i * 1.1
        for k, nm in enumerate(ch):
            mix.add(brass(hz(m(nm)), 1.0, 0.85), t0 + k * 0.03, -0.1 + k * 0.12)
            mix.add(choir(hz(m(nm)), 1.2, 0.5), t0, 0.0)
    for i, nm in enumerate(['D5', 'F#5', 'A5', 'D6']):
        mix.add(bell(hz(m(nm)), 2.0, 0.5), 4.4 + i * 0.12, 0.2)
    for i in range(6):
        mix.add(kick(0.5, 0.8, tune=0.9), i * 1.1, 0.0)
        mix.add(tom(90, 0.5, 0.4), i * 1.1 + 0.5, 0.3)
    return finish(mix, wet=0.3, target_rms=0.165)


def song_death():
    """阵亡：D 小调下行，8 秒，无节拍，拖尾"""
    mix = Mix(8.0, tail=3.0)
    for i, nm in enumerate(['D4', 'C4', 'A#3', 'A3']):
        mix.add(choir(hz(m(nm)), 2.6, 0.7, seed=40 + i), i * 0.9, -0.2 + i * 0.12)
        mix.add(pad(hz(m(nm) - 12), 3.0, 0.5), i * 0.9, 0.0)
    mix.add(sub_drone(hz(m('D1')), 7.4, 1.0), 0)
    mix.add(kick(1.2, 1.0, tune=0.55), 0, 0.0)
    for i, nm in enumerate(['D5', 'A4', 'F4', 'D4']):
        mix.add(bell(hz(m(nm)), 2.4, 0.45), 1.2 + i * 0.55, 0.35)
    return finish(mix, wet=0.38, target_rms=0.15)


# ---------------------------------------------------------------- 主流程
SONGS = [
    ('bgm-f1', song_f1, '灰烬地牢'),
    ('bgm-f2', song_f2, '熔火回廊'),
    ('bgm-f3', song_f3, '以太圣殿'),
    ('boss1', song_boss1, 'BOSS1 · 灰烬监工'),
    ('boss2', song_boss2, 'BOSS2 · 熔心魔像'),
    ('boss3', song_boss3, 'BOSS3 · 以太之核'),
    ('win', song_win, '通关'),
    ('death', song_death, '阵亡'),
]


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    os.makedirs(OUT, exist_ok=True)
    report = {}
    for name, fn, label in SONGS:
        if only and only != name:
            continue
        t0 = time.time()
        audio = fn()
        wav = os.path.join(OUT, name + '.wav')
        write_wav(wav, audio)
        ogg = os.path.join(OUT, name + '.ogg')
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', wav,
               '-c:a', 'libvorbis', '-q:a', '5', ogg]
        subprocess.run(cmd, check=True)
        dur = len(audio) / SR
        size = os.path.getsize(ogg)
        report[name] = {'label': label, 'seconds': round(dur, 2), 'bytes': size,
                        'secs_render': round(time.time() - t0, 1)}
        print(f'{name:8s} {dur:6.2f}s  {size/1024:8.1f} KB  render {time.time()-t0:5.1f}s', flush=True)
        os.remove(wav)
    if not only:
        md = os.path.join(OUT, '_render-report.json')
        with open(md, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print('TOTAL', sum(r['bytes'] for r in report.values()) / 1048576, 'MB')


if __name__ == '__main__':
    main()
