# -*- coding: utf-8 -*-
"""从 Mixkit（免费商用、无需署名）抓一整套 SFX，归一化到峰值 -12dBFS，转 Ogg Vorbis 单声道。

用法: python fetch_sfx_mixkit.py [--force]
输出: <audio_dir>/sfx/sfx-<event>-<n>.ogg + manifest-sfx-samples.json
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

AUDIO = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AUDIO, 'sfx')
TMP = os.path.join(AUDIO, '_tmp_mixkit')
FFMPEG = r'C:\Users\MECHREVO\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin\ffmpeg.exe'
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

PLAN = {
    'swing': [1476, 1506, 2158],
    'hit': [2072, 2153],
    'heavy': [833, 2155],
    'kill': [2352, 2151],
    'shoot': [1670, 1681],
    'arrow': [2771, 2767],
    'dash': [1489, 1461],
    'hurt': [2148, 2143],
    'pickup': [866],
    'coin': [2069],
    'react': [2353],
    'boom': [1704],
    'chime': [253],
    'buy': [1993],
    'full': [2344],
    'dead': [1946],
    'chest': [195],
    'door': [1523],
    'boss': [1963],
}

TARGET_PEAK = -12.0
# 源端先压到 -14（给 Vorbis 解码过冲留 2dB），编码后再实测，超了就补一次增益
ENCODE_TARGET = -14.0
MAX_BOOST = 12.0

# 每条事件最多留多少秒（Mixkit 的 preview 是整段成品，尾巴太长会用糊整场战斗）
MAXDUR = {
    'swing': 0.35, 'hit': 0.22, 'heavy': 0.5, 'kill': 0.8, 'shoot': 0.3,
    'arrow': 0.3, 'dash': 0.4, 'hurt': 0.4, 'pickup': 0.6, 'coin': 0.4,
    'react': 0.6, 'boom': 1.2, 'chime': 0.8, 'buy': 0.6, 'full': 0.8,
    'dead': 1.6, 'chest': 1.0, 'door': 0.9, 'boss': 2.0,
}


def url_of(i):
    return 'https://assets.mixkit.co/active_storage/sfx/%d/%d-preview.mp3' % (i, i)


def download(i, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 2048:
        return
    req = urllib.request.Request(url_of(i), headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r, open(dst, 'wb') as f:
        f.write(r.read())


def peak_db(path):
    p = subprocess.run([FFMPEG, '-hide_banner', '-i', path, '-af', 'volumedetect',
                        '-f', 'null', '-'], capture_output=True, text=True, errors='ignore')
    m = re.search(r'max_volume:\s*(-?\d+(?:\.\d+)?) dB', p.stderr)
    return float(m.group(1)) if m else None


def convert(src, dst, maxdur):
    """两遍：先裁头尾+淡出成单声道 WAV（量真实峰值），再编码 Ogg。"""
    wav = dst + '.wav'
    fade = min(0.06, maxdur * 0.25)
    st = max(0.0, maxdur - fade)
    chain = (
        'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0,'
        'atrim=0:%.3f,asetpts=PTS-STARTPTS,' % maxdur +
        'afade=t=out:st=%.3f:d=%.3f' % (st, fade)
    )
    subprocess.run([FFMPEG, '-y', '-hide_banner', '-loglevel', 'error', '-i', src,
                    '-af', chain, '-ac', '1', '-ar', '44100', wav],
                   check=True, capture_output=True)
    pk = peak_db(wav)
    if pk is None:
        raise RuntimeError('mono peak unreadable')
    g = ENCODE_TARGET - pk
    g = min(g, MAX_BOOST)
    subprocess.run([FFMPEG, '-y', '-hide_banner', '-loglevel', 'error', '-i', wav,
                    '-af', 'volume=%.2fdB' % g, '-c:a', 'libvorbis', '-q:a', '6', dst],
                   check=True, capture_output=True)
    # 编码过冲兜底：解码实测超过 -12 就补一次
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
    return pk, out


def main():
    force = '--force' in sys.argv
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)
    manifest = {
        '_meta': {
            'source': 'Mixkit Free Sound Effects (assets.mixkit.co)',
            'license': 'Mixkit Free License - 免费商用、无需署名',
            'pipeline': 'fetch_sfx_mixkit.py: mp3 -> peak normalize -12dBFS -> ffmpeg libvorbis q6 / 44100Hz 单声道',
            'peak_rule_dbfs': TARGET_PEAK,
            'note': 'manifest 结构: 事件键 -> {files:[相对 art/audio 的路径]}; 游戏里同键优先播采样，缺文件回退程序化音。',
        }
    }
    report = []
    for ev, ids in PLAN.items():
        entry = {'files': [], 'ids': ids}
        for n, i in enumerate(ids, 1):
            mp3 = os.path.join(TMP, '%d.mp3' % i)
            name = 'sfx-%s-%02d.ogg' % (ev, n)
            ogg = os.path.join(OUT, name)
            try:
                download(i, mp3)
                mono_pk, out_pk = convert(mp3, ogg, MAXDUR.get(ev, 1.0))
                entry['files'].append('sfx/' + name)
                report.append('%s  id=%d  mono_peak=%.1f  out_peak=%s' %
                              (name, i, mono_pk, ('%.1f' % out_pk) if out_pk is not None else '?'))
            except Exception as e:  # noqa: BLE001
                report.append('%s  id=%d  FAILED: %s' % (name, i, e))
        manifest[ev] = entry
    out_json = os.path.join(AUDIO, 'manifest-sfx-samples.json')
    with open(out_json, 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=1)
    print('\n'.join(report))
    print('\nwrote', out_json)


if __name__ == '__main__':
    main()
