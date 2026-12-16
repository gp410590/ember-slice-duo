# -*- coding: utf-8 -*-
"""把第二轮选定的候选落成正式音效（旧文件备份到 sfx/_old/）并重写 manifest。

选择依据（2026-12-13 主人逐条听感）：
  swing  第一条保留（刃风干净）；第二三条改成纯 whoosh，不再有"砍到东西"
  hit    原来的太轻 -> 换成 punch 采样
  heavy  原来像格挡 -> 换成 impact 低沉重击
  kill   原来像擦刀/打到东西 -> 换成非金属的破碎 impact
  shoot  第一条保留，第二条换成更脆的
  arrow  第一条保留，第二条换成细 whoosh
  hurt   两条都换（原来不像挨打）
  react  换成 0.34s 的短爆炸
  full   合成警报音（三声双音）
  dead   合成下坠闷音
  chest  合成钟琴琶音（不再像开门）
  boss   合成低吼
"""
import json
import os
import shutil

AUDIO = os.path.dirname(os.path.abspath(__file__))
SFX = os.path.join(AUDIO, 'sfx')
OLD = os.path.join(SFX, '_old')

PLAN = {
    'swing': ['sfx-swing-01.ogg', 'alt-swing-01.ogg', 'alt-swing-02.ogg'],
    'hit':   ['alt-hit-01.ogg', 'alt-hit-02.ogg', 'alt-hit-03.ogg'],
    'heavy': ['alt-heavy-01.ogg', 'alt-heavy-02.ogg', 'alt-heavy-03.ogg'],
    'kill':  ['alt-kill-01.ogg', 'alt-kill-02.ogg', 'alt-kill-03.ogg'],
    'shoot': ['sfx-shoot-01.ogg', 'alt-shoot-01.ogg'],
    'arrow': ['sfx-arrow-01.ogg', 'alt-arrow-01.ogg'],
    'dash':  ['sfx-dash-01.ogg', 'sfx-dash-02.ogg'],
    'hurt':  ['alt-hurt-01.ogg', 'alt-hurt-02.ogg'],
    'pickup': ['sfx-pickup-01.ogg'],
    'coin':  ['sfx-coin-01.ogg'],
    'react': ['alt-react-01.ogg', 'alt-react-02.ogg'],
    'boom':  ['sfx-boom-01.ogg'],
    'chime': ['sfx-chime-01.ogg'],
    'buy':   ['sfx-buy-01.ogg'],
    'full':  ['alt-full-01.ogg'],
    'dead':  ['alt-dead-01.ogg'],
    'chest': ['alt-chest-01.ogg'],
    'door':  ['sfx-door-01.ogg'],
    'boss':  ['alt-boss-01.ogg'],
}


def main():
    os.makedirs(OLD, exist_ok=True)
    manifest = {}
    report = []
    for ev, srcs in PLAN.items():
        files = []
        for i, src in enumerate(srcs, 1):
            sp = os.path.join(SFX, src)
            if not os.path.exists(sp):
                print('MISSING', src)
                continue
            dst_name = 'sfx-%s-%02d.ogg' % (ev, i)
            dp = os.path.join(SFX, dst_name)
            # 旧文件先挪进 _old（如果目标名已存在且不是本次的源）
            if os.path.exists(dp) and os.path.abspath(dp) != os.path.abspath(sp):
                shutil.move(dp, os.path.join(OLD, dst_name))
            if os.path.abspath(dp) != os.path.abspath(sp):
                shutil.copy2(sp, dp)
            files.append('sfx/' + dst_name)
        manifest[ev] = {'files': files}
        report.append((ev, len(files)))
    # 清掉已经并进正式文件的 alt-* 副本（避免目录里一堆重复）
    for f in os.listdir(SFX):
        if f.startswith('alt-'):
            os.remove(os.path.join(SFX, f))
    manifest['_meta'] = {
        'source': 'Mixkit Free Sound Effects + 本地合成（gen_sfx 工具链）',
        'license': 'Mixkit Free License 免费商用无需署名；合成为自产，无版权问题',
        'round': 2,
        'note': 'manifest 结构: 事件键 -> {files:[相对 art/audio 的路径]}; 游戏里同键优先播采样，缺文件回退程序化音。',
        'why': '2026-12-13 按主人逐条听感重挑：挥砍只要刃风、受击要更重、爆炸要短、UI 类改合成。',
    }
    with open(os.path.join(AUDIO, 'manifest-sfx-samples.json'), 'w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)
    for ev, n in report:
        print('%-8s %d 条' % (ev, n))


if __name__ == '__main__':
    main()
