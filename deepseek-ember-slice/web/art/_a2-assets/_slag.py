#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""art-020：B 熔渣兽 4 向 78px（程序画，A2 风格）"""
import os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = (46, 28, 18)

# A2 色板里没有的深色，从样张的墙面/描边里取深色系，配熔渣橙
SK_DK = (46, 42, 56)      # 底
SK = (66, 60, 78)         # 主体
SK_HI = (88, 80, 100)     # 亮面
SK_TOP = (104, 96, 118)   # 背脊高光
SPIKE = (78, 70, 90)
SPIKE_HI = (110, 102, 124)
LAVA = (255, 132, 48)     # 熔渣裂口（唯一暖色）
LAVA_HI = (255, 208, 138)
CORE = (255, 244, 214)


def beast(d, cx, feet, facing='front'):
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
        d.rounded_rectangle([cx - bw // 2, body_top + 4, cx + bw // 2, body_bot], 20,
                            fill=SK + (255,), outline=OUT + (255,), width=3)
        # 两侧臀凸，破掉"沙发"轮廓
        for sx in (-1, 1):
            d.ellipse([cx + sx * 26 - 13, body_bot - 26, cx + sx * 26 + 13, body_bot + 4],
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
            d.rectangle([cx - hw // 2 + 5, body_bot + 3, cx + hw // 2 - 5, body_bot + 11],
                        fill=(28, 20, 14, 255))
            d.rectangle([cx - hw // 2 + 7, body_bot + 4, cx + hw // 2 - 7, body_bot + 9],
                        fill=LAVA + (255,))
            d.rectangle([cx - hw // 2 + 12, body_bot + 5, cx + hw // 2 - 12, body_bot + 7],
                        fill=LAVA_HI + (255,))
            d.rectangle([cx - 8, body_bot + 5, cx + 8, body_bot + 7], fill=CORE + (255,))
            for dx in (-16, 16):
                d.polygon([(cx + dx - 4, body_bot), (cx + dx + 4, body_bot),
                           (cx + dx, body_bot + 9)], fill=(255, 248, 228, 255))
            # 耳/角
            for dx in (-31, 24):
                d.polygon([(cx + dx, body_bot - 6), (cx + dx + 4, body_bot - 26),
                           (cx + dx + 10, body_bot - 4)], fill=SPIKE + (255,), outline=OUT + (255,))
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
        d.rounded_rectangle([cx + 16, body_top + 10, cx + 46, body_bot + 2], 12, fill=SK + (255,),
                            outline=OUT + (255,), width=3)
        d.polygon([(cx + 40, body_bot - 12), (cx + 48, body_bot - 4), (cx + 40, body_bot + 1)],
                  fill=SK + (255,), outline=OUT + (255,))
        d.rectangle([cx + 38, body_bot - 8, cx + 46, body_bot - 3], fill=(28, 20, 14, 255))
        d.rectangle([cx + 39, body_bot - 7, cx + 45, body_bot - 4], fill=LAVA + (255,))
        d.rectangle([cx + 41, body_bot - 6, cx + 44, body_bot - 5], fill=LAVA_HI + (255,))
        d.polygon([(cx + 20, body_top + 6), (cx + 24, body_top - 12), (cx + 30, body_top + 6)],
                  fill=SPIKE + (255,), outline=OUT + (255,))
        d.polygon([(cx + 34, body_top + 8), (cx + 38, body_top - 4), (cx + 42, body_top + 8)],
                  fill=SPIKE + (255,), outline=OUT + (255,))

    # 接触影
    d.ellipse([cx - 36, feet - 6, cx + 36, feet + 5], fill=(64, 38, 20, 70))


def build():
    CW, CH, FEET = 100, 96, 92
    sheet = Image.new('RGBA', (CW * 4, CH), (0, 0, 0, 0))
    for i, f in enumerate(['front', 'back', 'right']):
        cell = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
        beast(ImageDraw.Draw(cell), CW // 2, FEET, f)
        sheet.alpha_composite(cell, (i * CW, 0))
    # 左 = 右镜像
    right = sheet.crop((2 * CW, 0, 3 * CW, CH)).transpose(Image.FLIP_LEFT_RIGHT)
    sheet.alpha_composite(right, (3 * CW, 0))
    sheet.save(os.path.join(HERE, 'enemy-slag-4dir.png'))
    print('enemy-slag-4dir', sheet.size)


if __name__ == '__main__':
    build()
