import io
p = r'C:\Users\MECHREVO\Documents\deepseek-harness\default-workspace\games\elemental\art\_a2-assets\_slag.py'
s = io.open(p, encoding='utf-8').read()

# 身体：横宽但带臀凸与背脊轮廓（不再是规整圆角矩形）
s = s.replace("""        d.rounded_rectangle([cx - bw // 2, body_top, cx + bw // 2, body_bot], 18,
                            fill=SK + (255,), outline=OUT + (255,), width=3)""",
              """        d.rounded_rectangle([cx - bw // 2, body_top + 4, cx + bw // 2, body_bot], 20,
                            fill=SK + (255,), outline=OUT + (255,), width=3)
        # 两侧臀凸，破掉"沙发"轮廓
        for sx in (-1, 1):
            d.ellipse([cx + sx * 26 - 13, body_bot - 26, cx + sx * 26 + 13, body_bot + 4],
                      fill=SK + (255,), outline=OUT + (255,), width=3)""")

# 正面：角挪到身体外侧、嘴改成细长裂缝
s = s.replace("""            for dx in (-20, 20):
                d.polygon([(cx + dx, body_bot - 10), (cx + dx + 5, body_bot - 22),
                           (cx + dx + 9, body_bot - 8)], fill=SPIKE + (255,), outline=OUT + (255,))""",
              """            for dx in (-31, 24):
                d.polygon([(cx + dx, body_bot - 6), (cx + dx + 4, body_bot - 26),
                           (cx + dx + 10, body_bot - 4)], fill=SPIKE + (255,), outline=OUT + (255,))""")
s = s.replace("""            d.rectangle([cx - hw // 2 + 6, body_bot + 1, cx + hw // 2 - 6, body_bot + 12],
                        fill=LAVA + (255,))
            d.rectangle([cx - hw // 2 + 10, body_bot + 3, cx + hw // 2 - 10, body_bot + 8],
                        fill=LAVA_HI + (255,))
            d.rectangle([cx - 9, body_bot + 4, cx + 9, body_bot + 7], fill=CORE + (255,))""",
              """            d.rectangle([cx - hw // 2 + 5, body_bot + 3, cx + hw // 2 - 5, body_bot + 11],
                        fill=(28, 20, 14, 255))
            d.rectangle([cx - hw // 2 + 7, body_bot + 4, cx + hw // 2 - 7, body_bot + 9],
                        fill=LAVA + (255,))
            d.rectangle([cx - hw // 2 + 12, body_bot + 5, cx + hw // 2 - 12, body_bot + 7],
                        fill=LAVA_HI + (255,))
            d.rectangle([cx - 8, body_bot + 5, cx + 8, body_bot + 7], fill=CORE + (255,))""")

# 侧面：口鼻探出身体外，嘴缝在鼻端
s = s.replace("""        d.rounded_rectangle([cx + 18, body_top + 8, cx + 42, body_bot + 2], 10, fill=SK + (255,),
                            outline=OUT + (255,), width=3)
        d.rectangle([cx + 30, body_bot - 8, cx + 41, body_bot - 1], fill=LAVA + (255,))
        d.rectangle([cx + 33, body_bot - 6, cx + 39, body_bot - 3], fill=LAVA_HI + (255,))""",
              """        d.rounded_rectangle([cx + 16, body_top + 10, cx + 46, body_bot + 2], 12, fill=SK + (255,),
                            outline=OUT + (255,), width=3)
        d.polygon([(cx + 40, body_bot - 12), (cx + 48, body_bot - 4), (cx + 40, body_bot + 1)],
                  fill=SK + (255,), outline=OUT + (255,))
        d.rectangle([cx + 38, body_bot - 8, cx + 46, body_bot - 3], fill=(28, 20, 14, 255))
        d.rectangle([cx + 39, body_bot - 7, cx + 45, body_bot - 4], fill=LAVA + (255,))
        d.rectangle([cx + 41, body_bot - 6, cx + 44, body_bot - 5], fill=LAVA_HI + (255,))""")

io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
