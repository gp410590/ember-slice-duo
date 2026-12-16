# -*- coding: utf-8 -*-
"""列出 Mixkit 某分类下的音效（id + 标题 + 时长），用于人工挑选替换音效。

用法: python list_mixkit.py whoosh punch impact monster alarm
"""
import json
import re
import sys
import urllib.request

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/128.0 Safari/537.36')
BASE = 'https://mixkit.co'


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Referer': BASE + '/'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8', 'replace')


def main():
    for cat in sys.argv[1:]:
        url = '%s/free-sound-effects/%s/' % (BASE, cat)
        try:
            html = get(url)
        except Exception as e:
            print('== %s == 抓取失败: %s' % (cat, e))
            continue
        items = re.findall(r'href="([^"]*free-sound-effects[^"]*)"', html)
        ids = re.findall(r'assets\.mixkit\.co[^"\']*?/sfx/(\d+)/', html)
        uniq = []
        for i in ids:
            if i not in uniq:
                uniq.append(i)
        if uniq:
            print('== %s == 资源 id %d 个：%s' % (cat, len(uniq), ', '.join(uniq[:40])))
        if not items:
            print('== %s == 0 链接（页面 %d 字节），前几条 href：' % (cat, len(html)))
            for h in re.findall(r'href="([^"]{0,80})"', html)[:12]:
                print('   ', h)
            continue
        out, seen = [], set()
        for link in items:
            m = re.search(r'free-sound-effects/([a-z0-9\-]+?)-(\d+)/?$', link)
            if not m or m.group(2) in seen:
                continue
            seen.add(m.group(2))
            out.append((m.group(2), m.group(1)))
        print('== %s == %d 条（原始链接 %d 个，例：%s）' % (
            cat, len(out), len(items), ' | '.join(items[:3])))
        for sid, slug in out[:40]:
            print('  %-6s %s' % (sid, slug))


if __name__ == '__main__':
    main()
