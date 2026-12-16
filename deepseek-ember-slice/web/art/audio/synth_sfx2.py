# -*- coding: utf-8 -*-
"""第二轮：合成类事件（警报/死亡/宝箱/BOSS 吼）。采样库里挑不到合适的，就自己合成。

沿用 gen_sfx.py 的工具链与验收口径：44.1k 单声道、峰值 <= -12 dBFS、起音 <=5ms（警报/宝箱允许），
Ogg Vorbis -q:a 6。产物 alt-<事件>-NN.ogg，与采样候选放在一起供挑选。
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_sfx as G  # noqa: E402

AUDIO = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AUDIO, 'sfx')
SR = G.SR


def place(buf, sig, at_s):
    """把 sig 叠加到 buf 的 at_s 秒处（超出自动截断）。"""
    i = int(at_s * SR)
    j = min(len(buf), i + len(sig))
    if i >= len(buf):
        return
    buf[i:j] += sig[:j - i]


def beep(freq, dur, atk_ms=2.0, tau=0.06, harm=(1.0, 0.35, 0.12)):
    n = int(SR * dur)
    t = G.tvec(n)
    sig = np.zeros(n)
    for k, amp in enumerate(harm, 1):
        sig += amp * np.sin(2 * np.pi * freq * k * t)
    return sig * G.env_exp(n, atk_ms, tau)


def sfx_full():
    """槽满警报：三声急促双音（低-高），0.46s，听起来是「提示」不是「伤害」。"""
    dur = 0.46
    buf = np.zeros(int(SR * dur))
    for i, (f, at) in enumerate([(740, 0.00), (1108, 0.15), (740, 0.30)]):
        sig = beep(f, 0.12, atk_ms=1.5, tau=0.05)
        sig = G.soft_clip(G.norm_peak(sig, -6), 1.6)
        place(buf, sig, at)
    return G.norm_peak(buf, -12.0)


def sfx_dead():
    """玩家死亡：下坠的闷音 + 一层低频噪声，1.1s。不带科技感。"""
    dur = 1.1
    n = int(SR * dur)
    t = G.tvec(n)
    f = 340 * np.exp(np.log(70 / 340) * (t / t[-1]) ** 0.6)
    phase = 2 * np.pi * np.cumsum(f) / SR
    body = (np.sin(phase) + 0.4 * np.sin(2 * phase) + 0.18 * np.sin(3 * phase))
    body *= np.exp(-t / 0.42) * np.clip(t / 0.004, 0, 1)
    rng = np.random.default_rng(7)
    noise = G.fft_band(rng.standard_normal(n), 260, 1.6) * np.exp(-t / 0.30) * 0.5
    sig = G.soft_clip(body * 0.9 + noise, 1.2)
    return G.norm_peak(sig, -12.0)


def sfx_chest():
    """开宝箱：上行的钟琴琶音 + 一点高频闪烁，0.85s。没有木头吱呀声。"""
    dur = 0.85
    buf = np.zeros(int(SR * dur))
    notes = [(784, 0.00), (988, 0.07), (1175, 0.14), (1568, 0.22)]
    for f, at in notes:
        n = int(SR * 0.5)
        t = G.tvec(n)
        bell = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.16)
                + 0.35 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t / 0.09)
                + 0.15 * np.sin(2 * np.pi * f * 3.02 * t) * np.exp(-t / 0.05))
        place(buf, bell * np.clip(t / 0.002, 0, 1), at)
    add = np.zeros(int(SR * dur))
    rng = np.random.default_rng(21)
    spark = G.fft_band(rng.standard_normal(len(add)), 5200, 1.2) * np.exp(-G.tvec(len(add)) / 0.22)
    place(add, spark * 0.25, 0.05)
    return G.norm_peak(G.soft_clip(buf + add, 1.1), -12.0)


def sfx_boss():
    """BOSS 吼：低频锯齿 + 慢颤音 + 一层噪，1.6s。像野兽不像合成器。"""
    dur = 1.6
    n = int(SR * dur)
    t = G.tvec(n)
    vib = 1 + 0.06 * np.sin(2 * np.pi * 5.5 * t) + 0.03 * np.sin(2 * np.pi * 1.7 * t)
    f = (74 * np.exp(np.log(58 / 74) * (t / t[-1]))) * vib
    phase = 2 * np.pi * np.cumsum(f) / SR
    saw = 2 * ((phase / (2 * np.pi)) % 1.0) - 1.0
    growl = G.fft_band(saw, 180, 2.2) * 1.0 + G.fft_band(saw, 520, 1.4) * 0.35
    rng = np.random.default_rng(13)
    air = G.fft_band(rng.standard_normal(n), 900, 2.0) * 0.30
    air *= 0.6 + 0.4 * np.sin(2 * np.pi * 5.5 * t)
    env = np.clip(t / 0.18, 0, 1) * np.exp(-np.maximum(0, t - 0.35) / 0.55)
    sig = G.soft_clip((growl + air) * env, 1.8)
    return G.norm_peak(sig, -12.0)


def write(name, sig):
    wav = os.path.join(AUDIO, '_tmp2_%s.wav' % name)
    ogg = os.path.join(OUT, 'alt-%s.ogg' % name)
    G.write_wav(wav, sig)
    G.encode_fit(wav, ogg, target_db=-14.0)
    os.remove(wav)
    print('%-14s %.2fs peak=%s' % (os.path.basename(ogg), len(sig) / SR, G.check_peak(ogg, -12.0)))


def main():
    write('full-01', sfx_full())
    write('dead-01', sfx_dead())
    write('chest-01', sfx_chest())
    write('boss-01', sfx_boss())


if __name__ == '__main__':
    main()
