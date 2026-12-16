#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
元素地牢 · SFX 合成器（探针版：3 条）

协议（audio-002）：
  - Ogg Vorbis -q:a 6，44.1kHz 单声道
  - 单条峰值 <= -12 dBFS（硬约束）；RMS 尽量贴近 -20 dBFS
  - 起音 <= 5ms，不许开头淡入
  - 尾巴：攻击/受击 <= 0.5s

用法：
  python gen_sfx.py            # 生成探针 3 条到 ./sfx/
  python gen_sfx.py melee      # 只生成某一条

全部为代码合成（numpy + ffmpeg 编码），无采样、无第三方素材。
"""
import os
import sys
import json
import math
import wave
import struct
import subprocess
import tempfile

import numpy as np

SR = 44100
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sfx")
FFMPEG = "ffmpeg"


# ---------------------------------------------------------------- 基础工具
def tvec(n):
    return np.arange(n, dtype=np.float64) / SR


def fft_band(x, center, width_oct=1.0, tilt=0.0):
    """频域高斯带通。center 单位 Hz，width_oct 为 -3dB 带宽（八度）。"""
    n = len(x)
    spec = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(n, 1.0 / SR)
    freqs[0] = 1.0
    lo = center * 2 ** (-width_oct / 2.0)
    hi = center * 2 ** (width_oct / 2.0)
    # 用对数距离做高斯，低频侧更自然
    lf = np.log2(freqs / center)
    half = width_oct / 2.0
    g = np.exp(-0.5 * (lf / (half / 1.6)) ** 2)
    if tilt:
        g = g * (freqs / center) ** tilt
    out = np.fft.irfft(spec * g, n)
    return out


def env_exp(n, atk_ms=3.0, tau=0.1):
    """快起慢落包络。atk 线性 0→1，之后指数衰减。"""
    t = tvec(n)
    a = max(atk_ms, 0.2) / 1000.0
    env = np.exp(-t / tau)
    if a > 0:
        ramp = np.clip(t / a, 0.0, 1.0)
        env = env * ramp
    return env


def sweep(f0, f1, n, curve=1.0):
    """指数扫频，返回波形（积分相位）。"""
    t = tvec(n)
    k = np.exp(np.log(f1 / f0) * (t / t[-1]) ** curve)
    f = f0 * k
    phase = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(phase)


def norm_peak(x, db=-12.0):
    peak = np.max(np.abs(x))
    if peak <= 1e-12:
        return x
    return x * (10 ** (db / 20.0) / peak)


def soft_clip(x, drive=1.0):
    return np.tanh(x * drive) / np.tanh(drive)


def rms_db(x):
    return 20 * math.log10(max(np.sqrt(np.mean(x ** 2)), 1e-12))


def attack_ms(x, frac=0.9):
    """从 0 到峰值的 frac 用了多少 ms（判 5ms 起音）。"""
    a = np.abs(x)
    pk = a.max()
    if pk <= 1e-12:
        return 0.0
    idx = int(np.argmax(a >= pk * frac))
    return idx / SR * 1000.0


# ---------------------------------------------------------------- 三个音色
def sfx_melee():
    """近战挥砍：刃风为主，低频带体量，尾巴 <=0.35s。"""
    dur = 0.34
    n = int(SR * dur)
    rng = np.random.default_rng(11)
    t = tvec(n)

    noise = rng.standard_normal(n)
    bright = fft_band(noise, 2200, 2.2)
    dark = fft_band(noise, 760, 1.6)
    # 亮度随时间下坠：起手 2.2k，收势 760
    w = np.exp(-t / 0.075)
    air = bright * w + dark * (1.0 - w) * 0.85
    air = air * env_exp(n, atk_ms=1.5, tau=0.085)

    # 低频"呼"的体量
    body = sweep(120, 88, n, curve=1.6)
    body = body * env_exp(n, atk_ms=1.5, tau=0.055) * 0.42

    # 刃口金属感：极轻、只做一点"锐"
    edge = (np.sin(2 * np.pi * 2600 * t) + 0.6 * np.sin(2 * np.pi * 3900 * t))
    edge = edge * env_exp(n, atk_ms=0.8, tau=0.05) * 0.10

    # 0ms 的近脉冲"噗"：Vorbis 会把起音抹平，靠它把解码后 90% 峰值拉进 5ms
    gust = fft_band(rng.standard_normal(n), 5200, 3.0)
    gust = gust * env_exp(n, atk_ms=0.25, tau=0.0025) * 1.5

    mix = air * 1.0 + body * 0.45 + edge + gust
    mix = soft_clip(mix * 1.2, 1.1)
    # 收尾 30ms 淡出，防爆音（不影响起音）
    tail = int(SR * 0.03)
    mix[-tail:] *= np.linspace(1.0, 0.0, tail)
    return mix


def sfx_hit_light():
    """小怪受击：脆、短、尾巴 <=0.12s。"""
    dur = 0.14
    n = int(SR * dur)
    rng = np.random.default_rng(23)
    t = tvec(n)

    # 1) 高频撞击瞬态
    click = fft_band(rng.standard_normal(n), 5000, 1.8)
    click = click * env_exp(n, atk_ms=0.6, tau=0.006) * 1.6

    # 2) 木质"嗒"：音高快速下坠
    tok = sweep(560, 300, n, curve=1.0)
    tok = tok * env_exp(n, atk_ms=1.5, tau=0.028) * 0.75

    # 3) 中频碰撞体
    knock = fft_band(rng.standard_normal(n), 1500, 1.4)
    knock = knock * env_exp(n, atk_ms=1.0, tau=0.016) * 0.45

    # 4) 一点低频厚度（不能多，多了就"闷"）
    low = np.sin(2 * np.pi * 150 * t) * env_exp(n, atk_ms=1.0, tau=0.02) * 0.12

    mix = click + tok + knock + low
    mix = soft_clip(mix * 1.3, 1.2)
    tail = int(SR * 0.02)
    mix[-tail:] *= np.linspace(1.0, 0.0, tail)
    return mix


def sfx_crit():
    """暴击：能在普通受击之上叠出"亮"。双瞬态 + 上扬 zing + 金属余韵。"""
    dur = 0.38
    n = int(SR * dur)
    rng = np.random.default_rng(37)
    t = tvec(n)

    # 1) 双瞬态（相差 18ms，像"咔—锵"）
    click = np.zeros(n)
    for off, amp in ((0.000, 1.0), (0.018, 0.55)):
        i = int(off * SR)
        seg = fft_band(rng.standard_normal(n - i), 6200, 2.4)
        seg = seg * env_exp(len(seg), atk_ms=0.8, tau=0.006) * amp
        click[i:] += seg

    # 2) 上扬 zing：1.4k -> 3.2k
    zing = sweep(1400, 3200, n, curve=0.55)
    zing = zing * env_exp(n, atk_ms=4.0, tau=0.085) * 0.55
    zing += 0.3 * sweep(2800, 6400, n, curve=0.55) * env_exp(n, atk_ms=4.0, tau=0.06)

    # 3) 金属余韵：三个不谐和分音，轻微失谐
    ring = np.zeros(n)
    for f, a, d in ((3100, 0.30, 0.125), (4650, 0.20, 0.10), (6200, 0.13, 0.075)):
        ring += a * np.sin(2 * np.pi * (f * 1.002) * t) * env_exp(n, atk_ms=2.0, tau=d)
        ring += a * 0.5 * np.sin(2 * np.pi * (f * 0.997) * t) * env_exp(n, atk_ms=2.0, tau=d)

    # 4) 低频重击，给"这一下很重"的体感
    punch = sweep(110, 62, n, curve=1.8)
    punch = punch * env_exp(n, atk_ms=3.0, tau=0.06) * 0.42

    mix = click * 1.0 + zing + ring + punch
    mix = soft_clip(mix * 1.1, 1.05)
    tail = int(SR * 0.03)
    mix[-tail:] *= np.linspace(1.0, 0.0, tail)
    return mix


SOUNDS = {
    "sfx-atk-melee-01": sfx_melee,
    "sfx-hit-enemy-light": sfx_hit_light,
    "sfx-crit": sfx_crit,
}

# 响度整形：先 tanh 压瞬态峰、再归一到 -12dBFS，让 RMS 贴近 -20 左右。
# 键盘值：数值越大越"响"，但过头会闷。改完跑一遍看 report 里的 rms_dbfs。
LIMIT_DRIVE = {
    "sfx-atk-melee-01": 5.0,
    "sfx-hit-enemy-light": 1.9,
    "sfx-crit": 2.7,
}


# ---------------------------------------------------------------- 写出
def write_wav(path, mono):
    x = np.clip(mono, -1.0, 1.0)
    pcm = (x * 32767.0).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def encode_ogg(wav_path, ogg_path, extra_filter=None):
    cmd = [FFMPEG, "-y", "-loglevel", "error", "-i", wav_path]
    if extra_filter:
        cmd += ["-af", extra_filter]
    cmd += ["-c:a", "libvorbis", "-q:a", "6", "-ac", "1", "-ar", str(SR), ogg_path]
    subprocess.run(cmd, check=True)


def probe_ogg(path):
    """解码后实测峰值/均值（dBFS）。Vorbis 会有 0.5~2.5dB 的编码过冲，必须实测。"""
    out = subprocess.run(
        [FFMPEG, "-hide_banner", "-i", path, "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    maxv = meanv = None
    for line in out.splitlines():
        if "max_volume:" in line:
            maxv = float(line.split("max_volume:")[1].split("dB")[0])
        elif "mean_volume:" in line:
            meanv = float(line.split("mean_volume:")[1].split("dB")[0])
    return maxv, meanv


def encode_fit(wav_path, ogg_path, target_db=-12.0):
    """编码后实测；按差值迭代重编，保证 -12dBFS 是硬约束（Vorbis 会过冲 0.5~2.5dB）。"""
    offset = 0.0
    mx = mean = None
    for _ in range(6):
        filt = ("volume=%.2fdB" % offset) if abs(offset) > 0.01 else None
        encode_ogg(wav_path, ogg_path, extra_filter=filt)
        mx, mean = probe_ogg(ogg_path)
        if mx is None:
            break
        err = mx - target_db
        if -0.6 <= err <= 0.0:
            break            # 落在 -12.0 ~ -12.6 之间即收敛
        offset -= err + (0.25 if err > 0 else 0.0)
    return mx, mean


def check_peak(path, target_db=-12.0):
    mx, mean = probe_ogg(path)
    if mx is not None and mx > target_db + 0.05:
        return False, mx, mean
    return True, mx, mean


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    only = sys.argv[1] if len(sys.argv) > 1 else None
    report = []
    tmpdir = tempfile.mkdtemp(prefix="sfx_")
    for name, fn in SOUNDS.items():
        if only and only not in name:
            continue
        raw = fn()
        raw = np.tanh(raw * LIMIT_DRIVE.get(name, 1.0))
        # 源码电平整到 -13.5dBFS，给 Vorbis 过冲留余量；最终以解码实测为准
        raw = norm_peak(raw, db=-13.5)
        wav = os.path.join(tmpdir, name + ".wav")
        ogg = os.path.join(OUT_DIR, name + ".ogg")
        write_wav(wav, raw)
        mx, mean = encode_fit(wav, ogg, target_db=-12.0)
        item = {
            "name": name,
            "file": "sfx/%s.ogg" % name,
            "duration_s": round(len(raw) / SR, 3),
            "peak_dbfs_decoded": mx,
            "mean_dbfs_decoded": mean,
            "attack_ms_to_90pct": round(attack_ms(raw, 0.9), 2),
            "bytes": os.path.getsize(ogg),
        }
        report.append(item)
        print(json.dumps(item, ensure_ascii=False))

    rep_path = os.path.join(os.path.dirname(OUT_DIR), "_sfx-render-report.json")
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("report ->", rep_path)


if __name__ == "__main__":
    main()
