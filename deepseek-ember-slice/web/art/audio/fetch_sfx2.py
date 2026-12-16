# -*- coding: utf-8 -*-
"""第二轮：按用户听感意见换掉不合格的音效（Mixkit 候选，逐事件多给几条）。

- 只处理被点名的物理类事件；UI/警报类（full/dead/chest/boss）交给 synth_sfx2.py 合成。
- 产物命名 alt-<事件>-<n>.ogg，不覆盖第一轮文件；选定后再由 apply_sfx2.py 改成正式名。
- 与第一轮同一套归一化：silenceremove 头静音 -> atrim -> 淡出 -> 峰值 -14 -> 编码，超 -12 再补一次。
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

AUDIO = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AUDIO, 'sfx')
TMP = os.path.join(AUDIO, '_tmp_mixkit2')
FFMPEG = 'ffmpeg'
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/128.0 Safari/537.36')

# 事件 -> [(mixkit id, 备注)]；备注写我选它的理由，方便以后回溯
CAND = {
    'swing': [(1489, 'whoosh 干净，无撞击尾'), (1492, 'whoosh 偏低频'), (1714, 'whoosh 短促')],
    'hit':   [(2198, 'punch 轻'), (2151, 'punch 中'), (2149, 'punch 短')],
    'heavy': [(1143, 'impact 低沉重'), (2804, 'impact 闷'), (1279, 'impact 厚')],
    'kill':  [(2182, 'impact 破'), (2589, 'impact 软'), (2655, 'impact 碎')],
    'shoot': [(2154, 'punch 脆'), (2184, 'punch 短促')],
    'arrow': [(1490, 'whoosh 细'), (1486, 'whoosh 轻')],
    'hurt':  [(2174, 'punch 闷'), (2163, 'punch 厚'), (2141, 'punch 钝')],
    'react': [(2908, 'impact 短炸'), (2902, 'impact 小炸')],
}

# 每条最多留多少秒（比第一轮普遍更短：用户说爆炸尾太长）
MAXDUR = {
    'swing': 0.32, 'hit': 0.18, 'heavy': 0.42, 'kill': 0.55, 'shoot': 0.26,
    'arrow': 0.26, 'hurt': 0.34, 'react': 0.34,
}
ENCODE_TARGET = -14.0
TARGET_PEAK = -12.0
MAX_BOOST = 14.0


def url_for(i):
    return 'https://assets.mixkit.co/active_storage/sfx/%d/%d-preview.mp3' % (i, i)


def download(i, path):
    req = urllib.request.Request(url_for(i), headers={'User-Agent': UA, 'Referer': 'https://mixkit.co/'})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    with open(path, 'wb') as f:
        f.write(data)
    return len(data)


def peak_db(path):
    p = subprocess.run([FFMPEG, '-hide_banner', '-loglevel', 'info', '-i', path, '-af', 'volumedetect',
                        '-f', 'null', '-'], capture_output=True, text=True, errors='ignore')
    m = re.search(r'max_volume:\s*(-?[\d.]+) dB', p.stderr)
    return float(m.group(1)) if m else None


def dur_of(path):
    p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                        '-of', 'csv=p=0', path], capture_output=True, text=True)
    try:
        return float(p.stdout.strip())
    except ValueError:
        return None


def convert(src, dst, maxdur):
    wav = dst + '.wav'
    fade = min(0.05, maxdur * 0.3)
    st = max(0.0, maxdur - fade)
    chain = ('silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0,'
             'atrim=0:%.3f,asetpts=PTS-STARTPTS,afade=t=out:st=%.3f:d=%.3f' % (maxdur, st, fade))
    subprocess.run([FFMPEG, '-y', '-hide_banner', '-loglevel', 'error', '-i', src,
                    '-af', chain, '-ac', '1', '-ar', '44100', wav], check=True, capture_output=True)
    pk = peak_db(wav)
    if pk is None:
        raise RuntimeError('peak unreadable')
    g = min(ENCODE_TARGET - pk, MAX_BOOST)
    subprocess.run([FFMPEG, '-y', '-hide_banner', '-loglevel', 'error', '-i', wav,
                    '-af', 'volume=%.2fdB' % g, '-c:a', 'libvorbis', '-q:a', '6', dst],
                   check=True, capture_output=True)
    out = peak_db(dst)
    if out is not None and out > TARGET_PEAK:
        fix = TARGET_PEAK - 0.5 - out
        subprocess.run([FFMPEG, '-y', '-hide_banner', '-loglevel', 'error', '-i', dst,
                        '-af', 'volume=%.2fdB' % fix, '-c:a', 'libvorbis', '-q:a', '6', dst + '.fix.ogg'],
                       check=True, capture_output=True)
        os.replace(dst + '.fix.ogg', dst)
        out = peak_db(dst)
    try:
        os.remove(wav)
    except OSError:
        pass
    return out


def main():
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for ev, picks in CAND.items():
        nice = []
        for n, (mid, why) in enumerate(picks, 1):
            mp3 = os.path.join(TMP, '%s-%d-%d.mp3' % (ev, n, mid))
            dst = os.path.join(OUT, 'alt-%s-%02d.ogg' % (ev, n))
            try:
                if not os.path.exists(mp3):
                    download(mid, mp3)
                pk = convert(mp3, dst, MAXDUR[ev])
                rows.append({'event': ev, 'file': 'sfx/' + os.path.basename(dst), 'mixkit_id': mid,
                             'why': why, 'peak_dbfs': pk, 'dur_s': round(dur_of(dst) or 0, 2)})
                print('%-6s #%d id=%-5d %-22s peak=%s dur=%.2fs  (%s)' % (
                    ev, n, mid, os.path.basename(dst), pk, dur_of(dst) or 0, why))
            except Exception as e:
                print('%-6s #%d id=%-5d FAILED: %s' % (ev, n, mid, e))
    with open(os.path.join(AUDIO, 'manifest-sfx-alt.json'), 'w', encoding='utf-8') as f:
        json.dump({'_meta': {'round': 2, 'note': '第二轮候选，未启用；apply_sfx2.py 会把选中的改成正式名'},
                   'candidates': rows}, f, ensure_ascii=False, indent=2)
    print('manifest-sfx-alt.json 写入 %d 条' % len(rows))


if __name__ == '__main__':
    main()
