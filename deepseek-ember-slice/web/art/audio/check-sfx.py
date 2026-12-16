#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
元素地牢 · SFX 验收（纯只读）

对 sfx/ 下的 ogg 逐个解码实测，检查 audio-002 契约：
  - 格式 vorbis / 44100Hz / 单声道
  - 解码峰值 <= -12.0 dBFS
  - 起音 <= 5ms
  - 时长 <= 0.5s（攻击/受击）
另外打印频谱质心（前 60ms / 后 60ms）+ 主能量占比，用来判断"是什么音色"。

用法： python check-sfx.py [文件名...]
"""
import os
import sys
import glob
import json
import wave
import struct
import subprocess
import tempfile

import numpy as np

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
SFX_DIR = os.path.join(HERE, "sfx")


def decode(ogg_path):
    tmp = tempfile.mktemp(suffix=".wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", ogg_path,
                    "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", tmp], check=True)
    with wave.open(tmp, "rb") as w:
        ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    os.remove(tmp)
    x = np.frombuffer(raw, dtype="<i2").astype(np.float64) / 32768.0
    return x, ch, sr


def db(v):
    return 20 * np.log10(max(v, 1e-12))


def centroid(frame):
    if len(frame) < 64 or np.sum(frame ** 2) < 1e-12:
        return 0.0
    spec = np.abs(np.fft.rfft(frame * np.hanning(len(frame))))
    freqs = np.fft.rfftfreq(len(frame), 1.0 / SR)
    return float(np.sum(spec * freqs) / max(np.sum(spec), 1e-12))


def analyze(path):
    x, ch, sr = decode(path)
    peak = float(np.max(np.abs(x)))
    rms = float(np.sqrt(np.mean(x ** 2)))

    # 感知起音：用 3ms 短时 RMS 包络，看多久到包络峰值的 90%。
    # 单点峰值会被低频体量的首个波峰带偏（88Hz 半周期就 5.7ms），不代表"听起来慢"。
    win = int(0.003 * sr)
    hop = int(0.0005 * sr)
    env = np.array([np.sqrt(np.mean(x[i:i + win] ** 2))
                    for i in range(0, max(1, len(x) - win), hop)])
    emax = float(np.max(env)) if len(env) else 0.0
    if emax > 1e-9:
        attack = float(np.argmax(env >= emax * 0.9) * hop / sr * 1000.0)
        start_ratio = round(20 * np.log10(max(env[0], 1e-9) / emax), 1)
    else:
        attack, start_ratio = 0.0, 0.0

    k = int(0.06 * sr)
    head = centroid(x[:k])
    tail = centroid(x[max(0, len(x) - k):])
    band_lo = centroid(x)  # 全曲质心参考
    return {
        "file": os.path.basename(path),
        "channels": ch,
        "sample_rate": sr,
        "duration_s": round(len(x) / sr, 3),
        "peak_dbfs": round(db(peak), 1),
        "rms_dbfs": round(db(rms), 1),
        "attack_ms": round(attack, 2),
        "head_start_db": start_ratio,
        "centroid_head_hz": round(head),
        "centroid_tail_hz": round(tail),
        "centroid_all_hz": round(band_lo),
    }


MANIFEST = os.path.join(HERE, "manifest-sfx-samples.json")


def load_sample_set():
    """manifest 里登记过的采样（Mixkit）：格式/峰值照管，时长与起音按一次性音效放宽。"""
    try:
        with open(MANIFEST, "r", encoding="utf-8") as f:
            m = json.load(f)
    except Exception:
        return set()
    out = set()
    for k, v in m.items():
        if k.startswith("_"):
            continue
        for rel in (v.get("files") or []):
            out.add(os.path.basename(rel))
    return out


def main():
    args = sys.argv[1:]
    only_samples = "--samples" in args
    json_out = None
    if "--json" in args:
        i = args.index("--json")
        json_out = args[i + 1]
        del args[i:i + 2]
    args = [a for a in args if a != "--samples"]

    samples = load_sample_set()
    if only_samples:
        files = []
        if not samples:
            print("manifest 里没有采样条目：", MANIFEST)
            return 1
        for name in sorted(samples):
            p = os.path.join(SFX_DIR, name)
            if os.path.exists(p):
                files.append(p)
            else:
                print("缺文件:", name)
    else:
        pats = args or ["*.ogg"]
        files = []
        for p in pats:
            files += sorted(glob.glob(os.path.join(SFX_DIR, p)))
    if not files:
        print("没有找到 ogg：", SFX_DIR)
        return 1

    ok = True
    rows = []
    print("%-24s %6s %6s %6s %7s %8s %9s %9s" % (
        "file", "dur", "peak", "rms", "attack", "0ms_rel", "head_Hz", "all_Hz"))
    for f in files:
        r = analyze(f)
        is_sample = os.path.basename(f) in samples
        fails = []
        if r["channels"] != 1:
            fails.append("非单声道")
        if r["sample_rate"] != SR:
            fails.append("采样率不对")
        if r["peak_dbfs"] > -12.0 + 0.05:
            fails.append("峰值超 -12dBFS")
        if not is_sample:
            if r["attack_ms"] > 5.0:
                fails.append("起音 >5ms")
            if r["duration_s"] > 0.5:
                fails.append("尾巴 >0.5s")
            if r["head_start_db"] < -12.0:
                fails.append("开头淡入")
        r["is_sample"] = is_sample
        r["ok"] = not fails
        rows.append(r)
        print("%-24s %6.2f %6.1f %6.1f %7.2f %8.1f %9d %9d %s" % (
            r["file"], r["duration_s"], r["peak_dbfs"], r["rms_dbfs"],
            r["attack_ms"], r["head_start_db"], r["centroid_head_hz"],
            r["centroid_all_hz"], "OK" if not fails else "FAIL:" + ",".join(fails)))
        if fails:
            ok = False
    print("\n结论：", "全部通过" if ok else "有不合格项")
    if json_out:
        with open(json_out, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=1)
        print("明细 ->", json_out)
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
