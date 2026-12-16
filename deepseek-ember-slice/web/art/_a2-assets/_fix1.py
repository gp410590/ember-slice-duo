import io
p = r'C:\Users\MECHREVO\Documents\deepseek-harness\default-workspace\games\elemental\art\_a2-assets\_gen.py'
s = io.open(p, encoding='utf-8').read()

# ---------------- 1) 图标：先在 240 画，再缩到 48/24（原函数坐标是按 240 写死的）
old_ic = s[s.index("def icons():"):s.index("# ---------------------------------------------------------------- UI")]
new_ic = '''def icons():
    names = ['fire', 'water', 'wind', 'earth']
    canvas = Image.new('RGBA', (128 * 4, 200), (0, 0, 0, 0))
    for i, n in enumerate(names):
        im = getattr(S, 'icon_' + n)(240)          # 图标函数坐标按 240 写死，必须大图再缩
        im = G.trim(im, 4)
        c48 = im.resize((48, 48), Image.LANCZOS)
        c24 = im.resize((24, 24), Image.LANCZOS)
        x = i * 128 + 40
        canvas.alpha_composite(c48, (x, 18))
        canvas.alpha_composite(c24, (x + 12, 112))
    canvas.save(os.path.join(HERE, 'icons-a2.png'))
    print('icons-a2', canvas.size)
    return canvas


'''
s = s.replace(old_ic, new_ic)

# 元素槽里的图标同样用 240 再缩
s = s.replace("""            im = getattr(S, 'icon_' + n)(96)
            im = G.trim(im, 2).resize((34, 34), Image.LANCZOS)""",
              """            im = getattr(S, 'icon_' + n)(240)
            im = G.trim(im, 4).resize((34, 34), Image.LANCZOS)""")

# ---------------- 2) 傀儡重画：更大的头、明确的大钳、看得见的垂链
old_a = s[s.index("def automaton(d, cx, feet, facing='front'):"):s.index("def automaton_4dir():")]
new_a = '''def automaton(d, cx, feet, facing='front'):
    """78px：方肩 / 铁面 / 大方形钳 / 垂地锁链。细节按 78px 的可读性砍到最少几块。"""
    top = feet - 78
    # 腿
    for dx in (-11, 11):
        d.rectangle([cx + dx - 7, feet - 20, cx + dx + 7, feet - 3], fill=IRON_DK + (255,),
                    outline=OUT + (255,), width=3)
        d.rectangle([cx + dx - 9, feet - 6, cx + dx + 9, feet - 1], fill=STONE_DK + (255,),
                    outline=OUT + (255,), width=2)
    # 躯干
    ty0, ty1 = top + 26, feet - 18
    d.rectangle([cx - 19, ty0, cx + 19, ty1], fill=STONE + (255,), outline=OUT + (255,), width=3)
    d.rectangle([cx - 14, ty0 + 6, cx + 14, ty0 + 20], fill=STONE_DK + (255,),
                outline=OUT + (255,), width=2)
    d.rectangle([cx - 19, ty0 + 1, cx + 19, ty0 + 6], fill=BRASS + (255,))
    # 方肩（比躯干更宽，靠轮廓认出「方肩」）
    for sx in (-1, 1):
        x0 = cx + sx * 19 - (12 if sx < 0 else 0)
        d.rectangle([x0, ty0 - 6, x0 + 12, ty0 + 14], fill=IRON + (255,),
                    outline=OUT + (255,), width=3)
    # 大方形钳（垂到腿侧）
    fist_y = ty1 - 12
    for sx in (-1, 1):
        if facing == 'right' and sx < 0:
            continue
        bw = 20
        x0 = cx + sx * 30 - (bw // 2)
        if facing == 'right' and sx > 0:
            x0 += 6
        d.rectangle([x0, fist_y, x0 + bw, fist_y + 18], fill=IRON + (255,),
                    outline=OUT + (255,), width=3)
        d.rectangle([x0 + 3, fist_y + 3, x0 + bw - 3, fist_y + 7], fill=BRASS + (255,))
        d.line([x0 + bw // 2, fist_y + 9, x0 + bw // 2, fist_y + 16], fill=IRON_DK + (255,), width=2)
    # 头（铁面，明显比躯干小）
    hy0 = top + 2
    d.rectangle([cx - 12, hy0, cx + 12, hy0 + 22], fill=IRON + (255,), outline=OUT + (255,), width=3)
    if facing == 'front':
        d.rectangle([cx - 9, hy0 + 8, cx + 9, hy0 + 12], fill=SLIT + (255,))
        d.rectangle([cx - 8, hy0 + 15, cx - 4, hy0 + 19], fill=(28, 24, 32, 255))
        d.rectangle([cx + 4, hy0 + 15, cx + 8, hy0 + 19], fill=(28, 24, 32, 255))
    elif facing == 'back':
        d.rectangle([cx - 12, hy0, cx + 12, hy0 + 7], fill=STONE_DK + (255,))
        d.line([cx, hy0 + 3, cx, hy0 + 20], fill=OUT + (255,), width=3)
    else:                                     # right：侧面，只露一条缝
        d.rectangle([cx - 2, hy0 + 8, cx + 10, hy0 + 12], fill=SLIT + (255,))
        d.rectangle([cx - 12, hy0 + 2, cx - 2, hy0 + 22], fill=IRON_DK + (255,))
    # 垂链：从肩垂到地，离身 5px（否则 78px 下会糊进身体）
    for sx in (-1, 1):
        if facing == 'right' and sx < 0:
            continue
        bx = cx + sx * 34
        for j in range(6):
            cy = ty0 - 2 + j * 10
            d.ellipse([bx - 4, cy - 4, bx + 4, cy + 4], fill=(140, 136, 150, 255),
                      outline=OUT + (255,), width=2)
    d.ellipse([cx - 24, feet - 5, cx + 24, feet + 4], fill=(40, 26, 16, 60))


'''
s = s.replace(old_a, new_a)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('patched')
