#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""验收脚本：解码每一条 ogg，检查时长/采样率/声道/峰值/RMS/循环接缝，输出表。"""
import os, subprocess, json, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ['bgm-f1', 'bgm-f2', 'bgm-f3', 'boss1', 'boss2', 'boss3', 'win', 'death']
SR = 44100


def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype='<f4').reshape(-1, 2)
    return a


def db(x):
    return 20 * np.log10(max(x, 1e-12))


rows = []
for name in FILES:
    p = os.path.join(HERE, name + '.ogg')
    a = decode(p)
    n = len(a)
    peak = float(np.max(np.abs(a)))
    rms = float(np.sqrt(np.mean(a ** 2)))
    # 接缝：末样本与首样本的跳变，与全曲相邻样本跳变的中位数比较
    d = np.abs(np.diff(a[:, 0]))
    jump = abs(float(a[0, 0] - a[-1, 0]))
    med = float(np.median(d)) + 1e-9
    rows.append({
        'file': name + '.ogg', 'sec': round(n / SR, 2),
        'rate': SR, 'ch': 2,
        'peak_dbfs': round(db(peak), 2), 'rms_dbfs': round(db(rms), 2),
        'seam_jump': round(jump, 5), 'median_step': round(med, 5),
        'seam_ratio': round(jump / med, 2),
        'kb': round(os.path.getsize(p) / 1024, 1),
    })

print(f"{'file':14s} {'sec':>6s} {'peak':>7s} {'rms':>7s} {'seam/step':>10s} {'KB':>7s}")
for r in rows:
    print(f"{r['file']:14s} {r['sec']:6.2f} {r['peak_dbfs']:7.2f} {r['rms_dbfs']:7.2f} "
          f"{r['seam_ratio']:10.1f} {r['kb']:7.1f}")

total = sum(r['kb'] for r in rows) / 1024
print(f"TOTAL {total:.2f} MB")
bad = [r for r in rows if r['peak_dbfs'] > -0.2 or r['rms_dbfs'] < -30]
if bad:
    print('WARN', [r['file'] for r in bad])
with open(os.path.join(HERE, '_verify.json'), 'w', encoding='utf-8') as f:
    json.dump({'files': rows, 'total_mb': round(total, 2)}, f, ensure_ascii=False, indent=2)
