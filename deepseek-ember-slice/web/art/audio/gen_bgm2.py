#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《元素地牢》BGM v2 试验版 —— 只做第四段结构，不改乐器库。

问题（v1）：每首都是「4 小节和弦 × N 遍」，只有零星点缀在变，听 30 秒就等于听完。
做法（v2）：把一首拆成 前奏 / A / B(对比) / A2 / break / A3(加强)，
            靠「配器层次 + 和弦色彩 + 打击乐密度」推动，而不是靠换旋律。

复用 gen_bgm.py 的全部乐器与混音台（import 进来），只重写编曲。
用法:
    python gen_bgm2.py bgm-f1     # 渲染 1 首到 bgm-f1-v2.ogg
    python gen_bgm2.py all
"""
import os, sys, subprocess, time
import numpy as np
import gen_bgm as G

SR = G.SR
OUT = os.path.dirname(os.path.abspath(__file__))
m, hz = G.m, G.hz


def _ir(seconds, decay, seed):
    return G.make_ir(seconds=seconds, decay=decay, seed=seed)


def finish2(mix, wet=0.30, ir=None, cross=0.5, target_rms=0.165):
    """同 G.finish，但允许换一条更长的 IR（房间更大）。"""
    if ir is None:
        return G.finish(mix, wet=wet, cross=cross, target_rms=target_rms)
    L = G.convolve(mix.L, ir)
    R = G.convolve(mix.R, ir)
    n, tail = mix.n, mix.tail
    YL = mix.L[:n].copy()
    YR = mix.R[:n].copy()
    YL += wet * L[:n]
    YR += wet * R[:n]
    for arr, src in ((YL, L), (YR, R)):
        mm = min(tail, len(src) - n)
        if mm > 0:
            arr[:mm] += wet * src[n:n + mm]
    YL2 = YL + cross * np.roll(YR, 37)
    YR2 = YR + cross * np.roll(YL, 53)
    YL, YR = G.master_eq(YL2), G.master_eq(YR2)
    peak = max(np.max(np.abs(YL)), np.max(np.abs(YR))) + 1e-9
    YL /= peak
    YR /= peak
    rms = float(np.sqrt(np.mean(YL ** 2 + YR ** 2)) + 1e-12)
    g = min(target_rms / max(rms, 1e-9),
            0.93 / max(np.max(np.abs(YL)), np.max(np.abs(YR)), 1e-9))
    YL *= g
    YR *= g
    F = int(0.03 * SR)
    w = np.linspace(0, 1, F)
    w = w * w * (3 - 2 * w)
    for arr in (YL, YR):
        a0 = arr[0]
        arr[-F:] = arr[-F:] * (1 - w) + a0 * w
    return np.stack([YL, YR], axis=1)


# ------------------------------------------------------------------ 分轨织体
def drums_A(mix, t0, beat, bar_fill=False, dense=1.0):
    """A 段基本律动（和 v1 差不多，但力度有起伏）"""
    mix.add(G.kick(vel=1.0), t0, 0.0)
    mix.add(G.kick(0.36, 0.55), t0 + 2.5 * beat, -0.15)
    mix.add(G.kick(0.36, 0.45), t0 + 3.75 * beat, 0.2)
    mix.add(G.tom(78, 0.6, 0.55), t0 + 1.5 * beat, 0.1)
    for i in range(8):
        mix.add(G.hat(0.10, (0.30 if i % 2 else 0.18) * dense), t0 + i * 0.5 * beat, 0.4)
    if bar_fill:
        for j, v in enumerate([0.35, 0.5, 0.7, 0.9]):
            mix.add(G.snare(0.22, v), t0 + (3 + j * 0.25) * beat, 0.0)


def drums_B(mix, t0, beat):
    """B 段：半速、留白、只有心跳与远处金属"""
    mix.add(G.kick(0.5, 1.0, tune=0.86), t0, 0.0)
    mix.add(G.tom(52, 1.0, 0.7), t0 + 2 * beat, -0.1)
    mix.add(G.clank(180, 1.2, 0.25), t0 + 3.2 * beat, 0.45)
    mix.add(G.hat(0.16, 0.12, open_=True), t0 + 1.5 * beat, 0.3)


def drums_A3(mix, t0, beat):
    """加强段：双踩 + 十六分踩镲 + 铜管重音前的空隙"""
    for i in (0, 0.75, 1.5, 2.0, 2.75, 3.5):
        mix.add(G.kick(0.34, 0.95 if i in (0, 2.0) else 0.7), t0 + i * beat, 0.0)
    for i in range(16):
        mix.add(G.hat(0.07, 0.26 if i % 4 == 0 else 0.12), t0 + i * 0.25 * beat, 0.42)
    mix.add(G.snare(0.24, 0.85), t0 + beat, 0.0)
    mix.add(G.snare(0.24, 0.9), t0 + 3 * beat, 0.0)
    mix.add(G.tom(64, 0.5, 0.6), t0 + 3.5 * beat, -0.2)


def bass_A(mix, t0, beat, root, rough=3.2, vel=0.9):
    for i in range(8):
        p = root + (0 if i < 4 else (3 if i == 6 else 5))
        mix.add(G.bass(hz(p), beat * 0.46, vel, rough=rough), t0 + i * 0.5 * beat, -0.05)


def pad_bed(mix, t0, dur, notes, gain=0.5, pan=0.0):
    for i, nm in enumerate(notes):
        mix.add(G.pad(hz(m(nm)), dur, gain), t0, pan + (i - 1) * 0.12)


# ------------------------------------------------------------------ 曲子
def song_f1_v2():
    """灰烬地牢 v2：D 小调 96BPM，40 小节 = 前奏4 / A8 / B8 / A2 8 / break4 / A3 8"""
    beat = 60 / 96
    bar = 4 * beat
    bars = 40
    mix = G.Mix(bars * bar, tail=3.2)
    roots = [m('D2'), m('D2'), m('A#1'), m('C2')]
    chords = [['D3', 'F3', 'A3'], ['A#2', 'D3', 'F3'],
              ['G2', 'A#2', 'D3'], ['A2', 'C#3', 'E3']]
    # B 段借用 Bb 大调色彩，把"往下走"变成"打开"
    chordsB = [['A#3', 'D4', 'F4'], ['G3', 'A#3', 'D4'],
               ['F3', 'A3', 'C4'], ['A3', 'C#4', 'E4']]

    # 全程底噪声：灰烬/风
    wash = G.bp_noise(int(bars * bar * SR), 120, 900, 1.2) * 0.05
    mix.add(wash, 0, 0.0)

    for b in range(bars):
        t0 = b * bar
        c = b % 4

        # ---------------- 前奏 0-3：只有 drone + 远处钟 + 稀疏风
        if b < 4:
            if b == 0:
                mix.add(G.sub_drone(hz(m('D2') - 12), bar * 3.9, 0.85), t0)
                pad_bed(mix, t0, bar * 3.8, chords[0], gain=0.45)
            if b == 1:
                for i, nm in enumerate(['D5', 'F5']):
                    mix.add(G.bell(hz(m(nm)), 2.4, 0.45 - i * 0.1), t0 + i * 1.8 * beat, -0.3)
            if b == 3:
                mix.add(G.bp_noise(int(bar * SR), 300, 2400, 1.4) * 0.10, t0)
                for i, nm in enumerate(['D4', 'F4', 'A4']):
                    mix.add(G.pad(hz(m(nm)), bar * 1.2, 0.35), t0 + i * 0.15, -0.2)
            continue

        # ---------------- A 段 4-11
        if 4 <= b < 12:
            drums_A(mix, t0, beat, bar_fill=(b % 4 == 3))
            bass_A(mix, t0, beat, roots[c])
            if b == 4:
                mix.add(G.sub_drone(hz(roots[0] - 12), bar * 7.8, 0.8), t0)
                pad_bed(mix, t0, bar * 7.6, chords[0], gain=0.5)
            if b % 4 == 1:
                for i, nm in enumerate(['D5', 'F5', 'A5']):
                    mix.add(G.bell(hz(m(nm)), 1.6, 0.5 - i * 0.08), t0 + i * beat, -0.35)
            if b % 7 == 5:
                mix.add(G.clank(150 + 40 * (b % 3), 0.9, 0.35), t0 + 1.75 * beat, 0.5)
            continue

        # ---------------- B 段 12-19：半速 + 人声铺底 + 大和弦
        if 12 <= b < 20:
            drums_B(mix, t0, beat)
            if b == 12:
                mix.add(G.sub_drone(hz(m('A#1') - 12), bar * 7.8, 0.85), t0)
            if b % 2 == 0:
                cc = chordsB[(b // 2) % 4]
                for i, nm in enumerate(cc):
                    mix.add(G.choir(hz(m(nm)), bar * 1.9, 0.42, seed=b * 7 + i), t0, -0.1 + i * 0.1)
                for i, nm in enumerate(cc):
                    mix.add(G.pad(hz(m(nm)), bar * 1.9, 0.4), t0, 0.1 - i * 0.1)
            if b % 4 == 1:
                mix.add(G.bell(hz(m('F5')), 2.6, 0.4), t0 + 2 * beat, 0.4)
            continue

        # ---------------- A2 20-27：回到律动，加锯齿对位
        if 20 <= b < 28:
            drums_A(mix, t0, beat, bar_fill=(b % 4 == 3), dense=1.15)
            bass_A(mix, t0, beat, roots[c], rough=3.4, vel=0.95)
            if b % 4 == 0:
                pad_bed(mix, t0, bar * 3.9, chords[c], gain=0.48)
            if b % 4 in (2, 3):
                for i, nm in enumerate(['A5', 'F5', 'D5']):
                    mix.add(G.saw_lead(hz(m(nm)), beat * 0.9, 0.28, nh=8),
                            t0 + (1.5 + i) * beat, 0.3)
            continue

        # ---------------- break 28-31：抽掉鼓，只留心跳与钟
        if 28 <= b < 32:
            if b == 28:
                mix.add(G.sub_drone(hz(m('D2') - 12), bar * 3.8, 0.8), t0)
                pad_bed(mix, t0, bar * 3.6, chords[0], gain=0.5)
            if b % 2 == 0:
                mix.add(G.kick(0.6, 1.0, tune=0.8), t0, 0.0)
            for i, nm in enumerate(['D5', 'E5', 'F5']):
                mix.add(G.bell(hz(m(nm)), 2.0, 0.4), t0 + (1 + i) * beat, -0.3 + i * 0.3)
            if b == 31:
                n = int(bar * SR)
                rise = G.bp_noise(n, 400, 5200, 1.6) * np.linspace(0, 0.16, n)
                mix.add(rise, t0, 0.0)
                for i, v in enumerate([0.4, 0.55, 0.7, 0.85]):
                    mix.add(G.snare(0.2, v), t0 + (3 + i * 0.25) * beat, 0.0)
            continue

        # ---------------- A3 32-39：最满，加铜管重音
        drums_A3(mix, t0, beat)
        bass_A(mix, t0, beat, roots[c], rough=3.6, vel=1.0)
        if b % 4 == 0:
            pad_bed(mix, t0, bar * 3.9, chords[c], gain=0.55)
            mix.add(G.sub_drone(hz(roots[c] - 12), bar * 3.8, 0.7), t0)
        if b % 4 == 3:
            for i, nm in enumerate(['D4', 'F4', 'A4', 'D5']):
                mix.add(G.brass(hz(m(nm)), beat * 0.8, 0.6), t0 + (3 + i * 0.25) * beat, 0.1)
        if b % 8 == 5:
            for i, nm in enumerate(['A5', 'G5', 'F5', 'D5']):
                mix.add(G.saw_lead(hz(m(nm)), beat * 0.85, 0.3, nh=9),
                        t0 + i * beat, -0.25)

    return finish2(mix, wet=0.30, ir=_ir(3.2, 0.75, 23))


SONGS = [('bgm-f1', song_f1_v2, '灰烬地牢 v2（四段结构）')]


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    for name, fn, label in SONGS:
        if only and only not in (name, 'all'):
            continue
        t0 = time.time()
        audio = fn()
        wav = os.path.join(OUT, name + '-v2.wav')
        G.write_wav(wav, audio)
        ogg = os.path.join(OUT, name + '-v2.ogg')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav,
                        '-c:a', 'libvorbis', '-q:a', '5', ogg], check=True)
        dur = len(audio) / SR
        peak = float(np.max(np.abs(audio)))
        rms = float(np.sqrt(np.mean(audio ** 2)))
        print(f'{name}-v2  {dur:6.2f}s  {os.path.getsize(ogg)/1024:7.1f} KB  '
              f'peak {peak:.3f}  rms {rms:.3f}  render {time.time()-t0:5.1f}s', flush=True)
        os.remove(wav)


if __name__ == '__main__':
    main()
