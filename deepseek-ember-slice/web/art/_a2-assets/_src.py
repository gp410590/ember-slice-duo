#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""风格样张 A2 —— 只修三处（墙厚度 / 风土图标 / 道具接缝），其余照 A 版。
输出：scene-A2.png（960×600）、style-sheet-A2.png
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageEnhance, ImageFont

import gen as G
from gen import (W, H, OUT, FLOOR_A, FLOOR_B, GROUT, WALL_T, WALL_F, WALL_F2,
                 CREAM, FIRE, FIRE_MID, FIRE_HI, FIRE_CORE, WATER, WATER_HI, GOLD,
                 thick_outline, posterize, white_to_alpha, trim, fit_h, cell,
                 glow, shadow, floor, door, torch, fire_field, water_field,
                 bullet, spark, dmg_text, ui, sprite, FB)

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.abspath(os.path.join(HERE, '..'))
CLOUD = os.path.join(ART, '_c-slice-cloud')
F_R = r'C:\Windows\Fonts\msyh.ttc'

# A2 新增：墙的四个面 + 道具色板（全部从场景色板里派生，别引入第二套色）
WALL_TOP_hi = (240, 190, 128)      # 墙顶面亮
WALL_TOP = (226, 172, 110)         # 墙顶面
WALL_LIP = (196, 146, 94)          # 顶面与立面的棱
WALL_FACE = (158, 106, 62)         # 内立面
WALL_FACE_dk = (140, 92, 52)
FOOT = (96, 62, 36)                # 墙脚影
WOOD = (190, 126, 72)
WOOD_HI = (214, 150, 92)
WOOD_DK = (160, 102, 58)
BONE = (238, 226, 200)
BONE_DK = (206, 190, 160)
PROP_OUT = (46, 28, 18)            # = OUT，道具与角色同款描边

WALL_TOP_H = 40      # 墙顶面高度（厚度感）
WALL_FACE_H = 98     # 内立面高度
WALL_TOTAL = WALL_TOP_H + WALL_FACE_H
CORNER_W = 56        # 左侧转角回墙宽度
CORNER_TOP = 18      # 回墙自己的顶面宽度
CORNER_BOTTOM = 330  # 回墙向下延伸到的 y


def wall2(d):
    """后墙：顶面 + 棱 + 内立面（砖） + 墙脚影；左侧再加一段转角回墙。"""
    # ---- 后墙顶面
    d.rectangle([0, 0, W, WALL_TOP_H], fill=WALL_TOP + (255,))
    d.rectangle([0, 0, W, 12], fill=WALL_TOP_hi + (255,))
    d.line([0, 12, W, 12], fill=(210, 158, 100, 255), width=2)
    # 顶面砖缝（横向分区，弱对比）
    for x in range(0, W, 96):
        d.line([x, 12, x, WALL_TOP_H], fill=(210, 158, 100, 255), width=2)
    # ---- 棱：亮边 + 深描边 + 棱下暗带（三步，墙的厚度全靠这一条读出来）
    d.rectangle([0, WALL_TOP_H - 10, W, WALL_TOP_H], fill=WALL_LIP + (255,))
    d.line([0, WALL_TOP_H - 10, W, WALL_TOP_H - 10], fill=(248, 202, 148, 255), width=4)
    d.line([0, WALL_TOP_H, W, WALL_TOP_H], fill=OUT + (255,), width=5)
    d.rectangle([0, WALL_TOP_H + 5, W, WALL_TOP_H + 13], fill=(112, 74, 40, 255))

    # ---- 内立面（砖）：错缝 + 每块宽度不同，别排成木条
    d.rectangle([0, WALL_TOP_H, W, WALL_TOTAL], fill=(96, 62, 34, 255))
    rnd = np.random.RandomState(23)
    bh = 30
    yy = WALL_TOP_H + 16
    row = 0
    while yy < WALL_TOTAL - 4:
        x = -rnd.randint(10, 60)
        while x < W:
            bw = rnd.choice([52, 64, 78, 90])
            col = WALL_FACE if rnd.rand() > .5 else WALL_FACE_dk
            d.rectangle([x + 4, yy, x + bw - 4, yy + bh - 4], fill=col + (255,))
            d.rectangle([x + 4, yy, x + bw - 4, yy + 3],
                        fill=tuple(min(255, v + 24) for v in col) + (255,))
            d.rectangle([x + 4, yy + bh - 8, x + bw - 4, yy + bh - 4],
                        fill=tuple(max(0, v - 20) for v in col) + (255,))
            x += bw
        yy += bh
        row += 1
    d.line([0, WALL_TOTAL, W, WALL_TOTAL], fill=OUT + (255,), width=5)

    # ---- 墙脚影：压在地面上，向下渐隐
    foot = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(foot)
    for i in range(22):
        a = int(110 * (1 - i / 22) ** 1.5)
        fd.rectangle([0, WALL_TOTAL + 2 + i, W, WALL_TOTAL + 3 + i], fill=FOOT + (a,))
    return foot


def corner_wall(d):
    """左侧转角回墙：顶面窄条（亮）+ 朝右的内立面（竖砖）+ 下端断面 + 墙脚影。
    先铺一块不透明底，把后墙的砖面盖掉，交界才不打架。"""
    x_top = CORNER_TOP
    x1 = CORNER_W
    y0 = WALL_TOP_H
    y1 = CORNER_BOTTOM

    # 底：整块铺掉（覆盖后墙在同一区域的砖）
    d.rectangle([0, y0, x1, y1], fill=WALL_FACE + (255,))
    # 内立面竖砖
    for i, y in enumerate(range(y0 + 6, y1 - 6, 24)):
        col = WALL_FACE if i % 2 == 0 else WALL_FACE_dk
        d.rectangle([x_top + 4, y, x1 - 3, y + 20], fill=col + (255,))
        d.line([x_top + 4, y, x1 - 3, y], fill=tuple(min(255, v + 30) for v in col) + (255,), width=3)
    # 顶面窄条（亮）—— 这是「墙有厚度」的关键
    d.rectangle([0, y0, x_top, y1], fill=WALL_TOP + (255,))
    d.rectangle([0, y0, 5, y1], fill=WALL_TOP_hi + (255,))
    d.line([x_top, y0, x_top, y1], fill=(196, 146, 94, 255), width=3)
    # 下端断面（墙的「厚度端」）
    d.rectangle([0, y1, x1, y1 + 12], fill=WALL_FACE_dk + (255,))
    d.rectangle([0, y1, x1, y1 + 5], fill=WALL_TOP + (255,))
    # 轮廓
    d.line([x_top, y0, x_top, y1], fill=OUT + (255,), width=4)
    d.line([x1, y0, x1, y1], fill=OUT + (255,), width=4)
    d.line([0, y0, x1, y0], fill=OUT + (255,), width=4)
    d.rectangle([0, y1, x1, y1 + 12], outline=OUT + (255,), width=4)
    # 与后墙的交界：一道内角暗线（结构缝）
    d.line([x1 + 2, y0, x1 + 2, y1 + 12], fill=OUT + (255,), width=3)
    # 墙脚影
    foot = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(foot)
    for i in range(18):
        a = int(105 * (1 - i / 18) ** 1.5)
        fd.rectangle([x1 + 3 + i, y0, x1 + 4 + i, y1 + 12 + i], fill=FOOT + (a,))
    for i in range(10):
        a = int(70 * (1 - i / 10) ** 1.5)
        fd.rectangle([0, y1 + 12, x1 + 2, y1 + 12 + i], fill=FOOT + (a,))
    return foot


# ---------------------------------------------------------------- 道具（统一描边/色板/接触影）
def contact(img, cx, feet, w, alpha=58):
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([cx - w / 2, feet - 7, cx + w / 2, feet + 7], fill=(74, 46, 26, alpha))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))


def draw_props(img, d):
    # 木箱
    x, y = 96, 470
    d.rectangle([x - 34, y - 40, x + 34, y + 12], fill=WOOD + (255,), outline=PROP_OUT + (255,), width=3)
    d.rectangle([x - 34, y - 40, x + 34, y - 30], fill=WOOD_HI + (255,), outline=PROP_OUT + (255,), width=3)
    d.line([(x - 34, y - 40), (x + 34, y + 12)], fill=PROP_OUT + (255,), width=3)
    d.line([(x + 34, y - 40), (x - 34, y + 12)], fill=PROP_OUT + (255,), width=3)
    d.rectangle([x - 34, y - 4, x + 34, y + 12], fill=WOOD_DK + (255,), outline=PROP_OUT + (255,), width=3)
    d.rectangle([x - 8, y - 12, x + 8, y + 4], fill=GOLD + (255,), outline=PROP_OUT + (255,), width=3)

    # 陶罐
    cx, cy = 856, 372
    d.ellipse([cx - 24, cy - 34, cx + 24, cy + 10], fill=(176, 106, 62, 255), outline=PROP_OUT + (255,), width=3)
    d.arc([cx - 20, cy - 26, cx + 6, cy + 4], 110, 250, fill=(212, 146, 92, 255), width=5)
    d.rectangle([cx - 15, cy - 44, cx + 15, cy - 32], fill=WOOD_HI + (255,), outline=PROP_OUT + (255,), width=3)
    d.arc([cx - 12, cy - 44, cx + 12, cy - 30], 200, 340, fill=(238, 186, 132, 255), width=3)

    # 骨头堆
    bx, by = 236, 356
    for (p0, p1) in [((bx - 20, by - 6), (bx + 6, by + 6)), ((bx + 2, by - 10), (bx + 20, by + 2))]:
        d.line([p0, p1], fill=BONE + (255,), width=7)
        d.line([p0, p1], fill=PROP_OUT + (255,), width=9)
        d.line([p0, p1], fill=BONE + (255,), width=5)
    for (hx, hy) in [(bx + 6, by + 6), (bx + 20, by + 2)]:
        d.ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=BONE + (255,), outline=PROP_OUT + (255,), width=3)
        d.arc([hx - 7, hy - 7, hx + 7, hy + 7], 200, 330, fill=BONE_DK + (255,), width=2)


# ---------------------------------------------------------------- 风 / 土 图标（24px 也要认得出）
def icon_wind(S=240):
    """锥形弧（风锥）+ 一片叶子。轮廓大、内部只两阶，24px 下仍读得出「风」。"""
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx, cy = S // 2, S // 2
    # 风锥：左边粗、向右收成尖（两条弧 + 上下两条边）
    cone = [(30, cy - 62), (150, cy - 30), (196, cy), (150, cy + 30), (30, cy + 62)]
    d.polygon(cone, fill=WIND + (255,))
    # 锥里的第二阶（下半暗一档）
    d.polygon([(30, cy + 6), (150, cy + 4), (196, cy), (150, cy + 30), (30, cy + 62)],
              fill=(150, 202, 186, 255))
    # 弧线：顺着锥口三道（表示气流）
    for i, (yy, wd) in enumerate([(cy - 30, 9), (cy, 11), (cy + 30, 9)]):
        d.arc([60, yy - 26, 176, yy + 26], 200, 340, fill=WIND_HI + (255,), width=wd)
    # 叶子（右上）：两片瓣 + 叶脉
    leaf = [(cx + 52, cy - 92), (cx + 96, cy - 44), (cx + 62, cy - 6), (cx + 30, cy - 48)]
    d.polygon(leaf, fill=(150, 214, 190, 255))
    d.line([(cx + 52, cy - 88), (cx + 62, cy - 14)], fill=(96, 158, 136, 255), width=6)
    return thick_outline(im, 6)


def icon_earth(S=240):
    """岩块：左上亮面 / 右下暗面两块多边形 + 两个碎石。整体比地面暗一档。"""
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # 主体（暗）
    body = [(38, 176), (52, 104), (104, 62), (176, 68), (206, 128), (184, 190), (110, 206), (58, 202)]
    d.polygon(body, fill=EARTH + (255,))
    # 亮面（左上）
    d.polygon([(52, 104), (104, 62), (176, 68), (128, 116), (66, 128)], fill=EARTH_HI + (255,))
    # 暗面（右下）
    d.polygon([(128, 116), (206, 128), (184, 190), (110, 206), (92, 168)], fill=EARTH_DK + (255,))
    # 高光棱
    d.line([(52, 104), (104, 62), (176, 68)], fill=(214, 176, 128, 255), width=7)
    # 两颗碎石
    d.polygon([(196, 196), (232, 188), (238, 214), (206, 222)], fill=EARTH + (255,))
    d.line([(196, 196), (232, 188)], fill=EARTH_HI + (255,), width=5)
    d.polygon([(24, 210), (54, 206), (58, 226), (30, 230)], fill=EARTH_DK + (255,))
    return thick_outline(im, 6)


EARTH_DK = (92, 64, 40)
EARTH = (124, 88, 56)
EARTH_HI = (172, 128, 82)
WIND = (176, 226, 208)
WIND_HI = (238, 250, 244)


def icon_fire(S=240):
    """火：照 A 版原样（不改）"""
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = S // 2
    outer = [(cx, 26), (cx + 46, 92), (cx + 66, 150), (cx + 56, 196), (cx + 26, 214),
             (cx - 26, 214), (cx - 58, 192), (cx - 68, 150), (cx - 44, 96)]
    d.polygon(outer, fill=FIRE + (255,))
    inner = [(cx, 92), (cx + 30, 148), (cx + 24, 190), (cx - 22, 190), (cx - 32, 148)]
    d.polygon(inner, fill=FIRE_MID + (255,))
    d.polygon([(cx, 138), (cx + 14, 186), (cx - 14, 186)], fill=FIRE_HI + (255,))
    im = thick_outline(im, 5)
    d2 = ImageDraw.Draw(im)
    d2.polygon([(cx, 150), (cx + 8, 184), (cx - 8, 184)], fill=(255, 252, 240, 255))
    return im


def icon_water(S=240):
    """水：照 A 版原样（不改）"""
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = S // 2
    d.polygon([(cx, 34), (cx + 30, 96), (cx - 30, 96)], fill=WATER + (255,))
    d.ellipse([cx - 30, 66, cx + 30, 128], fill=WATER + (255,))
    d.polygon([(cx, 62), (cx + 15, 100), (cx - 15, 100)], fill=WATER_HI + (255,))
    d.ellipse([cx - 92, 170, cx + 92, 232], fill=WATER + (255,))
    d.ellipse([cx - 56, 184, cx + 6, 206], fill=WATER_HI + (255,))
    for (dx, dy, r) in [(-104, 150, 12), (98, 142, 14), (76, 196, 9)]:
        d.ellipse([cx + dx - r, dy - r, cx + dx + r, dy + r], fill=WATER + (255,))
    return thick_outline(im, 5)


def gloss(im):
    g = Image.new('RGBA', im.size, (0, 0, 0, 0))
    a = im.split()[3].filter(ImageFilter.MaxFilter(15))
    g.putalpha(a.point(lambda v: int(v * 0.35)))
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.alpha_composite(g.filter(ImageFilter.GaussianBlur(6)))
    out.alpha_composite(im)
    return out


# ---------------------------------------------------------------- 场景
def build_scene():
    img = Image.new('RGBA', (W, H), FLOOR_A + (255,))
    d = ImageDraw.Draw(img)
    floor(d)
    wall2(d)
    img = Image.alpha_composite(img, wall2(d))       # 墙 + 墙脚影
    d = ImageDraw.Draw(img)
    img = Image.alpha_composite(img, corner_wall(d))  # 回墙的墙脚影
    d = ImageDraw.Draw(img)
    door(d, cx=520, bottom=WALL_TOTAL)
    torch(img, d, 600, 92)
    contact(img, 96, 482, 76)
    contact(img, 856, 386, 62)
    contact(img, 236, 368, 52)
    draw_props(img, d)

    g1 = sprite(os.path.join(CLOUD, 'grunt-4dir.png'), 88, 5, cell_w=110, cell_h=130)
    g2 = sprite(os.path.join(CLOUD, 'grunt-4dir.png'), 82, 5, cell_w=110, cell_h=130, bright=1.16)
    shadow(img, 330, 462, 74, 13, 58)
    img.alpha_composite(g1, (330 - g1.width // 2, 462 - g1.height))
    shadow(img, 636, 436, 78, 13, 58)
    img.alpha_composite(g2, (636 - g2.width // 2, 436 - g2.height))

    p = sprite(os.path.join(CLOUD, 'player-4dir.png'), 112, 5, 1.10, cell_w=120, cell_h=150)
    shadow(img, 462, 486, 66, 13, 66)
    img.alpha_composite(p, (462 - p.width // 2, 486 - p.height))
    glow(img, 484, 470, 46, (255, 200, 120), 50)

    for bx, by, r in [(516, 472, 4), (546, 464, 5), (572, 456, 5.5), (596, 450, 6)]:
        bullet(img, d, bx, by, r)
    spark(img, d, 600, 430)
    dmg_text(d, 606, 392, '12')

    fire_field(img, d, 782, 476, 0.92)
    water_field(img, d, 168, 496)

    ui(d)
    out = img.convert('RGB')
    out.save(os.path.join(HERE, 'scene-A2.png'))
    print('scene-A2', out.size)
    return out


# ---------------------------------------------------------------- 样张
def build_sheet(scene):
    SW, SH = 1600, 1300
    sheet = Image.new('RGBA', (SW, SH), (20, 15, 12, 255))
    d = ImageDraw.Draw(sheet)
    fb30 = ImageFont.truetype(FB, 30)
    fr17 = ImageFont.truetype(F_R, 17)
    fb17 = ImageFont.truetype(FB, 17)
    fr13 = ImageFont.truetype(F_R, 13)
    d.text((40, 26), '元素地牢 · 风格样张 A2（亮暖 cel · 只改墙厚度 / 风土图标 / 道具接缝）',
           font=fb30, fill=(255, 226, 182))
    d.text((40, 68), '3/4 顶视　·　平涂 2–3 阶　·　3px 深描边　·　高饱和暖底　·　大而亮的特效　·　无全局光照',
           font=fr17, fill=(176, 152, 128))

    sheet.paste(scene, (40, 108))
    d.rectangle([40, 108, 40 + 960 - 1, 108 + 600 - 1], outline=(70, 52, 38), width=2)
    d.text((40, 716), '一屏实际画面 960×600（原尺寸，未缩放）　—　墙现在有顶面 / 内立面 / 墙脚影 / 转角回墙四层',
           font=fr13, fill=(140, 118, 98))

    RX = 1044
    d.text((RX, 108), '角色 / 杂兵', font=fb17, fill=(255, 226, 182))
    p96 = sprite(os.path.join(CLOUD, 'player-4dir.png'), 96, 5, 1.08, 120, 150)
    p192 = sprite(os.path.join(CLOUD, 'player-4dir.png'), 192, 5, 1.08, 120, 150)
    sheet.alpha_composite(p96, (RX, 144))
    sheet.alpha_composite(p192, (RX + 120, 144))
    d.text((RX, 254), '96px 实装', font=fr13, fill=(150, 128, 108))
    d.text((RX + 120, 348), '×2 看描边', font=fr13, fill=(150, 128, 108))

    g78 = sprite(os.path.join(CLOUD, 'grunt-4dir.png'), 78, 5, 1.16, 110, 130)
    g156 = sprite(os.path.join(CLOUD, 'grunt-4dir.png'), 156, 5, 1.16, 110, 130)
    sheet.alpha_composite(g78, (RX + 300, 174))
    sheet.alpha_composite(g156, (RX + 400, 144))
    d.text((RX + 300, 266), '78px 杂兵', font=fr13, fill=(150, 128, 108))

    # 四元素
    d.text((RX, 372), '四元素（场的视觉语言）', font=fb17, fill=(255, 226, 182))
    IC = 116
    icons = [('火 燃烧/爆', icon_fire()), ('水 减速', icon_water()),
             ('风 击退', icon_wind()), ('土 石墙/重击', icon_earth())]
    for i, (lab, ic) in enumerate(icons):
        x = RX + (i % 2) * 236
        y = 406 + (i // 2) * 194
        small = gloss(ic.resize((IC, IC), Image.LANCZOS))
        sheet.alpha_composite(small, (x, y))
        d.text((x + 6, y + IC + 4), lab, font=fr13, fill=(214, 190, 166))

    # 24px 验收行
    d.text((RX, 806), '24px 实装尺寸（能认出才是合格）', font=fb17, fill=(255, 226, 182))
    xx = RX
    for lab, ic in [('火', icons[0][1]), ('水', icons[1][1]), ('风', icons[2][1]), ('土', icons[3][1])]:
        tiny = ic.resize((24, 24), Image.LANCZOS)
        tiny = thick_outline(tiny, 1, OUT) if False else tiny
        sheet.alpha_composite(tiny, (xx, 846))
        d.text((xx + 2, 874), lab, font=fr13, fill=(180, 156, 132))
        xx += 74

    # 色板
    d.text((RX, 912), '色板（8 色，未变）', font=fb17, fill=(255, 226, 182))
    chips = [('地面', FLOOR_A), ('地面暗', FLOOR_B), ('墙顶', WALL_TOP),
             ('墙面', WALL_FACE), ('描边', OUT), ('火', FIRE), ('水', WATER), ('金', GOLD)]
    for i, (lab, c) in enumerate(chips):
        x = RX + (i % 4) * 128
        y = 946 + (i // 4) * 90
        d.rounded_rectangle([x, y, x + 112, y + 50], radius=8, fill=c, outline=(70, 52, 38), width=2)
        d.text((x + 4, y + 54), lab, font=fr13, fill=(206, 184, 162))
        d.text((x + 4, y + 70), '#%02X%02X%02X' % c, font=fr13, fill=(132, 112, 94))

    # 尺寸可读性
    d.text((40, 746), '同一角色在四个尺寸下还认不认得出（这是为什么定 96）', font=fb17, fill=(255, 226, 182))
    xx = 60
    for hh, lab in [(96, '96 实装'), (72, '72'), (48, '48 小屏'), (32, '32 极端')]:
        sp = sprite(os.path.join(CLOUD, 'player-4dir.png'), hh, 5, 1.08, 120, 150)
        sheet.alpha_composite(sp, (xx, 1004 - hh))
        d.text((xx, 1014), lab, font=fr13, fill=(150, 128, 108))
        xx += hh + 62

    foot = ('A2 三处修改：① 墙＝顶面 46 + 棱 8 + 内立面 92 + 墙脚影 22 + 左侧回墙 68　'
            '② 风＝风锥 + 叶，土＝两阶岩块（比地面暗）　③ 道具统一 3px #2E1C12 + 同色板 + 接触影')
    d.text((40, 1244), foot, font=ImageFont.truetype(F_R, 15), fill=(196, 170, 142))

    sheet.convert('RGB').save(os.path.join(HERE, 'style-sheet-A2.png'))
    print('style-sheet-A2', sheet.size)
    return sheet


if __name__ == '__main__':
    sc = build_scene()
    build_sheet(sc)
