import io
p = r'C:\Users\MECHREVO\Documents\deepseek-harness\default-workspace\games\elemental\art\_a2-assets\_slag.py'
s = io.open(p, encoding='utf-8').read()
start = s.index("def beast(")
end = s.index("def build():")
new = '''def beast(d, cx, feet, facing='front'):
    """78px：横宽四足 / 背脊尖刺 / 熔渣裂口。
    结构（自下而上）：脚 92 → 腿 70..92 → 身 30..70 → 背刺 30 以上。"""
    body_top, body_bot = feet - 62, feet - 22          # 30 .. 70
    bw = 66

    def leg(x, w=12, h=20):
        d.rectangle([x, feet - h - 2, x + w, feet - 1], fill=SK_DK + (255,),
                    outline=OUT + (255,), width=3)
        d.rectangle([x - 3, feet - 8, x + w + 3, feet - 1], fill=SK + (255,),
                    outline=OUT + (255,), width=3)

    if facing in ('front', 'back'):
        # 四条腿（前排在最下、后排略高，形成纵深）
        leg(cx - 30, 12, 18)
        leg(cx + 18, 12, 18)
        leg(cx - 20, 10, 14)
        leg(cx + 10, 10, 14)
        # 身体：横宽、上圆下平
        d.rounded_rectangle([cx - bw // 2, body_top, cx + bw // 2, body_bot], 18,
                            fill=SK + (255,), outline=OUT + (255,), width=3)
        d.rounded_rectangle([cx - bw // 2 + 7, body_top + 5, cx + bw // 2 - 10, body_top + 17], 8,
                            fill=SK_HI + (255,))
        # 背脊尖刺（5 根，中间高）
        for i, sx in enumerate(range(cx - 26, cx + 27, 13)):
            hh = (20, 24, 26, 22, 18)[i]
            d.polygon([(sx - 2, body_top + 8), (sx + 5, body_top - hh + 8), (sx + 12, body_top + 8)],
                      fill=SPIKE + (255,), outline=OUT + (255,))
            d.line([sx + 5, body_top - hh + 12, sx + 5, body_top + 2], fill=SPIKE_HI + (255,), width=2)
        if facing == 'front':
            # 头：正面，往前探出一截，大嘴发光
            hw = 50
            d.rounded_rectangle([cx - hw // 2, body_bot - 12, cx + hw // 2, body_bot + 16], 12,
                                fill=SK + (255,), outline=OUT + (255,), width=3)
            d.rectangle([cx - hw // 2 + 6, body_bot + 1, cx + hw // 2 - 6, body_bot + 12],
                        fill=LAVA + (255,))
            d.rectangle([cx - hw // 2 + 10, body_bot + 3, cx + hw // 2 - 10, body_bot + 8],
                        fill=LAVA_HI + (255,))
            d.rectangle([cx - 9, body_bot + 4, cx + 9, body_bot + 7], fill=CORE + (255,))
            for dx in (-16, 16):
                d.polygon([(cx + dx - 4, body_bot), (cx + dx + 4, body_bot),
                           (cx + dx, body_bot + 9)], fill=(255, 248, 228, 255))
            # 耳/角
            for dx in (-20, 20):
                d.polygon([(cx + dx, body_bot - 10), (cx + dx + 5, body_bot - 22),
                           (cx + dx + 9, body_bot - 8)], fill=SPIKE + (255,), outline=OUT + (255,))
        else:
            # 背：只见臀与尾，无脸
            d.ellipse([cx - 24, body_bot - 10, cx + 24, body_bot + 14], fill=SK + (255,),
                      outline=OUT + (255,), width=3)
            d.ellipse([cx - 14, body_bot - 4, cx + 14, body_bot + 8], fill=SK_HI + (255,))
            d.polygon([(cx - 4, body_bot + 10), (cx + 4, body_bot + 10), (cx, body_bot + 24)],
                      fill=SPIKE + (255,), outline=OUT + (255,))
    else:
        # 侧面：长身，头在右端
        leg(cx - 28, 11, 18)
        leg(cx - 8, 10, 14)
        leg(cx + 8, 11, 18)
        leg(cx + 26, 10, 14)
        d.rounded_rectangle([cx - 34, body_top, cx + 26, body_bot], 16, fill=SK + (255,),
                            outline=OUT + (255,), width=3)
        d.rounded_rectangle([cx - 30, body_top + 5, cx + 18, body_top + 16], 8, fill=SK_HI + (255,))
        for i, sx in enumerate(range(cx - 24, cx + 18, 12)):
            hh = (18, 24, 26, 20)[i]
            d.polygon([(sx - 2, body_top + 8), (sx + 4, body_top - hh + 8), (sx + 10, body_top + 8)],
                      fill=SPIKE + (255,), outline=OUT + (255,))
            d.line([sx + 4, body_top - hh + 12, sx + 4, body_top + 2], fill=SPIKE_HI + (255,), width=2)
        # 头（前端，带角与发光嘴）
        d.rounded_rectangle([cx + 18, body_top + 8, cx + 42, body_bot + 2], 10, fill=SK + (255,),
                            outline=OUT + (255,), width=3)
        d.rectangle([cx + 30, body_bot - 8, cx + 41, body_bot - 1], fill=LAVA + (255,))
        d.rectangle([cx + 33, body_bot - 6, cx + 39, body_bot - 3], fill=LAVA_HI + (255,))
        d.polygon([(cx + 20, body_top + 6), (cx + 24, body_top - 12), (cx + 30, body_top + 6)],
                  fill=SPIKE + (255,), outline=OUT + (255,))
        d.polygon([(cx + 34, body_top + 8), (cx + 38, body_top - 4), (cx + 42, body_top + 8)],
                  fill=SPIKE + (255,), outline=OUT + (255,))

    # 接触影
    d.ellipse([cx - 36, feet - 6, cx + 36, feet + 5], fill=(64, 38, 20, 70))


'''
s = s[:start] + new + s[end:]
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
