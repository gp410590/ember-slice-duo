import io
p = r'C:\Users\MECHREVO\Documents\deepseek-harness\default-workspace\games\elemental\art\_a2-assets\_gen.py'
s = io.open(p, encoding='utf-8').read()

s = s.replace("    pl = Image.open(os.path.join(HERE, 'player-a2-4dir.png'))",
              "    pl = Image.open(os.path.join(HERE, 'player-anime-4dir.png'))")
s = s.replace("    en = Image.open(os.path.join(HERE, 'enemy-automaton-4dir.png'))",
              "    en = Image.open(os.path.join(HERE, 'enemy-slag-4dir.png'))")
s = s.replace("'player-a2-4dir   96px   前 / 后 / 右 / 左'",
              "'player-anime-4dir   96px   前 / 后 / 右 / 左（二次元提灯人）'")
s = s.replace("'cell 106×116 · 脚底线 y=110 · 3px #2E1C12'",
              "'cell 72×116 · 脚底线 y=110 · 3px #2E1C12 · 旧兜帽版 player-a2-4dir.png 留档'")
s = s.replace("'enemy-automaton-4dir   78px   前 / 后 / 右 / 左'",
              "'enemy-slag-4dir   78px   前 / 后 / 右 / 左（B 熔渣兽）'")
s = s.replace("'cell 100×96 · 脚底线 y=92 · 方肩/铁面/大方形钳/垂链离身 6px'",
              "'cell 152×100 · 脚底线 y=92 · 横宽四足/背脊尖刺/熔渣裂口 · 侧向更宽（133px）'")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
