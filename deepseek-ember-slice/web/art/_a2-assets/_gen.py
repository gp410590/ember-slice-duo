#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""art-019：A2 风格第一批游戏资产（一间房可玩切片用）

产出（全部在 art/_a2-assets/）：
  room-a2-clean.png        960×600  房间（墙四层 + 转角回墙 + 门 + 火把），无角色/道具
  player-a2-4dir.png       4 格透明  96px  前/后/右/左
  enemy-automaton-4dir.png 4 格透明  78px  前/后/右/左（C 地牢傀儡）
  props-a2.png             3 格透明  木箱 / 陶罐 / 骨头
  icons-a2.png             4×2      火水风土 48px + 24px
  ui-a2.png                3 件       HP 条 / 武器槽 / 元素槽
  contact-sheet.png                  接触表
"""
import os
import sys
import importlib.util

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, '..', '_sample-soul'))
sys.path.insert(0, SRC)

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402
import gen as G  # noqa: E402

spec = importlib.util.spec_from_file_location('a2src', os.path.join(HERE, '_src.py'))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

W, H = G.W, G.H
OUT = G.OUT                       # (46,28,18) = #2E1C12
FB = G.FB
F_R = r'C:\Windows\Fonts\msyh.ttc'
CLOUD = os.path.join(os.path.abspath(os.path.join(HERE, '..')), '_c-slice-cloud')

STONE = (74, 76, 96)              # 傀儡石头
STONE_DK = (52, 54, 72)
IRON = (96, 96, 110)              # 锈铁
IRON_DK = (66, 66, 80)
BRASS = (150, 118, 62)
BRASS_HI = (200, 162, 96)
SLIT = (255, 201, 107)
GOLD = G.GOLD


# ---------------------------------------------------------------- 房间
def door_a3(d, cx, bottom):
    """A3：门框提亮一档 + 金属门楣（带铆钉），不再像壁炉。"""
    w, h = 104, 116
    x0, y0 = cx - w // 2, bottom - h
    FRAME = (196, 146, 92)
    FRAME_HI = (232, 186, 130)
    FRAME_DK = (128, 86, 52)

    # 外框（提亮）
    d.rectangle([x0 - 18, y0 - 26, x0 + w + 18, bottom], fill=FRAME + (255,))
    d.rectangle([x0 - 18, y0 - 26, x0 + w + 18, y0 - 8], fill=FRAME_HI + (255,))
    d.rectangle([x0 - 18, bottom - 10, x0 + w + 18, bottom], fill=FRAME_DK + (255,))
    # 金属门楣
    d.rectangle([x0 - 26, y0 - 34, x0 + w + 26, y0 - 16], fill=BRASS + (255,))
    d.rectangle([x0 - 26, y0 - 34, x0 + w + 26, y0 - 28], fill=BRASS_HI + (255,))
    for i in range(4):
        rx = x0 - 18 + i * 34
        d.ellipse([rx - 3, y0 - 26, rx + 3, y0 - 20], fill=(96, 72, 40, 255))
    d.rectangle([x0 - 26, y0 - 34, x0 + w + 26, y0 - 16], outline=OUT + (255,), width=3)
    # 门柱
    for i in (0, 1):
        px = x0 - 14 + i * (w + 4)
        d.rectangle([px, y0 - 10, px + 14, bottom], fill=(210, 158, 100, 255),
                    outline=OUT + (255,), width=3)
        d.rectangle([px + 2, y0 - 6, px + 6, bottom - 4], fill=(238, 196, 142, 255))
    # 门洞（上暗下暖）
    d.rectangle([x0, y0, x0 + w, bottom], fill=(44, 28, 20, 255))
    for i, al in [(0, 30), (12, 46), (24, 68)]:
        d.rectangle([x0 + 6 + i, bottom - 40 + i, x0 + w - 6 - i, bottom - 2],
                    fill=(255, 168, 88, al))
    d.polygon([(x0 + 6, bottom - 2), (x0 + w - 6, bottom - 2),
               (x0 + w - 30, bottom - 20), (x0 + 30, bottom - 20)],
              fill=(255, 196, 130, 165))
    d.rectangle([x0, y0, x0 + w, bottom], outline=OUT + (255,), width=4)
    d.rectangle([x0 - 18, y0 - 26, x0 + w + 18, bottom], outline=OUT + (255,), width=4)


def room():
    img = Image.new('RGBA', (W, H), G.FLOOR_A + (255,))
    d = ImageDraw.Draw(img)
    G.floor(d)
    S.wall2(d)
    img = Image.alpha_composite(img, S.wall2(d))
    d = ImageDraw.Draw(img)
    img = Image.alpha_composite(img, S.corner_wall(d))
    d = ImageDraw.Draw(img)
    door_a3(d, 520, S.WALL_TOTAL)
    G.torch(img, d, 600, 92)
    out = img.convert('RGB')
    out.save(os.path.join(HERE, 'room-a2-clean.png'))
    print('room-a2-clean', out.size)
    return out


# ---------------------------------------------------------------- 玩家四向
def player_4dir():
    src = Image.open(os.path.join(CLOUD, 'player-4dir.png')).convert('RGBA')
    cw, ch = 120, 150
    CW, CHH, FEET = 106, 116, 110
    canvas = Image.new('RGBA', (CW * 4, CHH), (0, 0, 0, 0))
    for i in range(4):
        c = src.crop((i * cw, 0, (i + 1) * cw, ch))
        c = G.trim(c, 2)
        k = 96 / c.height
        c = c.resize((max(1, int(c.width * k)), 96), Image.LANCZOS)
        c = G.thick_outline(c, 3, OUT)
        x = i * CW + (CW - c.width) // 2
        canvas.alpha_composite(c, (x, FEET - c.height))
    canvas.save(os.path.join(HERE, 'player-a2-4dir.png'))
    print('player-a2-4dir', canvas.size)
    return canvas


# ---------------------------------------------------------------- 傀儡四向
def automaton(d, cx, feet, facing='front'):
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
        bx = cx + sx * 36
        for j in range(6):
            cy = ty0 + 2 + j * 11
            if j % 2 == 0:
                d.ellipse([bx - 5, cy - 3, bx + 5, cy + 3], fill=(158, 154, 168, 255),
                          outline=OUT + (255,), width=2)
            else:
                d.ellipse([bx - 3, cy - 5, bx + 3, cy + 5], fill=(128, 124, 140, 255),
                          outline=OUT + (255,), width=2)
    d.ellipse([cx - 24, feet - 5, cx + 24, feet + 4], fill=(40, 26, 16, 60))


def automaton_4dir():
    CW, CHH, FEET = 100, 96, 92
    canvas = Image.new('RGBA', (CW * 4, CHH), (0, 0, 0, 0))
    for i, fc in enumerate(['front', 'back', 'right', 'right']):
        cellimg = Image.new('RGBA', (CW, CHH), (0, 0, 0, 0))
        d = ImageDraw.Draw(cellimg)
        automaton(d, CW // 2, FEET, fc)
        if i == 3:   # 左 = 右的镜像
            cellimg = cellimg.transpose(Image.FLIP_LEFT_RIGHT)
        canvas.alpha_composite(cellimg, (i * CW, 0))
    canvas.save(os.path.join(HERE, 'enemy-automaton-4dir.png'))
    print('enemy-automaton-4dir', canvas.size)
    return canvas


# ---------------------------------------------------------------- 道具
def props():
    CW, CHH = 96, 96
    canvas = Image.new('RGBA', (CW * 3, CHH), (0, 0, 0, 0))
    for i, fn in enumerate([G.prop_crate, G.prop_pot, G.prop_bones]):
        c = Image.new('RGBA', (CW, CHH), (0, 0, 0, 0))
        d = ImageDraw.Draw(c)
        d.ellipse([CW // 2 - 26, CHH - 12, CW // 2 + 26, CHH - 2], fill=(74, 46, 26, 58))
        fn(d, CW // 2 - 24, CHH - 22)
        canvas.alpha_composite(c, (i * CW, 0))
    canvas.save(os.path.join(HERE, 'props-a2.png'))
    print('props-a2', canvas.size)
    return canvas


# ---------------------------------------------------------------- 图标
def icons():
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


# ---------------------------------------------------------------- UI
def ui_assets():
    CW, CHH = 340, 240
    canvas = Image.new('RGBA', (CW, CHH), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    f14 = ImageFont.truetype(FB, 14)
    f13 = ImageFont.truetype(F_R, 13)

    # HP 条
    d.rounded_rectangle([8, 10, 8 + 300, 10 + 26], 13, fill=(38, 24, 18, 220),
                        outline=OUT + (255,), width=3)
    d.rounded_rectangle([12, 14, 12 + 292, 14 + 18], 9, fill=(96, 60, 44, 255))
    d.rounded_rectangle([12, 14, 12 + 214, 14 + 18], 9, fill=(214, 92, 74, 255))
    d.rounded_rectangle([12, 14, 12 + 214, 14 + 10], 9, fill=(240, 138, 110, 255))

    # 武器槽
    y = 56
    for i, nm in enumerate(['断岩刀', '潮汐枪']):
        x = 8 + i * 158
        d.rounded_rectangle([x, y, x + 150, y + 30], 6, fill=(38, 24, 18, 225),
                            outline=(GOLD if i == 0 else (110, 92, 74)) + (255,), width=3)
        d.rounded_rectangle([x + 6, y + 6, x + 26, y + 24], 3,
                            fill=(120, 92, 60, 255) if i == 0 else (86, 104, 120, 255),
                            outline=OUT + (255,), width=2)
        d.text((x + 34, y + 6), nm, font=f14, fill=(240, 226, 190))

    # 元素槽（4 格）
    y = 104
    for i, n in enumerate(['fire', 'water', 'wind', 'earth']):
        x = 8 + i * 60
        d.rounded_rectangle([x, y, x + 52, y + 52], 8, fill=(38, 24, 18, 225),
                            outline=OUT + (255,), width=3)
        if i < 2:  # 装填中的两格有彩芯
            im = getattr(S, 'icon_' + n)(240)
            im = G.trim(im, 4).resize((34, 34), Image.LANCZOS)
            canvas.alpha_composite(im, (x + 9, y + 9))
        else:
            d.rounded_rectangle([x + 14, y + 14, x + 38, y + 38], 4, fill=(58, 40, 30, 255))

    # 房间名条
    room = '第 1 层 · 灰烬地牢 · 2 / 12'
    tw = d.textlength(room, font=f14)
    d.rounded_rectangle([8, 176, 8 + tw + 28, 176 + 28], 10, fill=(30, 20, 16, 210),
                        outline=OUT + (255,), width=3)
    d.text((22, 182), room, font=f14, fill=(240, 232, 214))
    d.text((8, 212), 'ui-a2.png  HP 条 / 武器槽 / 元素槽 / 房间名条', font=f13, fill=(120, 100, 84))

    canvas.save(os.path.join(HERE, 'ui-a2.png'))
    print('ui-a2', canvas.size)
    return canvas


# ---------------------------------------------------------------- 接触表
def contact_sheet(room_im, pl, en, pr, ic, ui):
    SW, SH = 1560, 1250
    card = Image.new('RGBA', (SW, SH), (24, 17, 13, 255))
    d = ImageDraw.Draw(card)
    fb24 = ImageFont.truetype(FB, 24)
    fb17 = ImageFont.truetype(FB, 17)
    fr13 = ImageFont.truetype(F_R, 13)

    d.text((32, 20), '元素地牢 · A2 风格第一批资产（一间房可玩切片）', font=fb24, fill=(244, 232, 210))
    d.text((32, 52), '全部程序合成 · 3px #2E1C12 描边 · 2–3 阶平涂 · 无全局光 · 色板与 A2 样张同一套',
           font=fr13, fill=(170, 150, 128))

    # 左列：房间
    card.alpha_composite(room_im.resize((640, 400), Image.LANCZOS).convert('RGBA'), (32, 92))
    d.rectangle([32, 92, 672, 492], outline=(120, 92, 66), width=2)
    d.text((32, 500), 'room-a2-clean.png   960×600（缩至 640×400 展示）', font=fr13, fill=(206, 184, 158))
    d.text((32, 518), '墙＝顶面 40 + 棱 + 内立面 98 + 墙脚影 22；左侧转角回墙 56 宽；门框提亮 + 金属门楣',
           font=fr13, fill=(160, 140, 118))

    # 左列：图标
    y = 556
    d.text((32, y), 'icons-a2   火 / 水 / 风 / 土    48px（上）· 24px（下，1:1 实装）', font=fb17,
           fill=(236, 220, 196))
    card.alpha_composite(ic, (32, y + 28))

    # 左列：UI
    y2 = y + 28 + ic.height + 24
    d.text((32, y2), 'ui-a2    HP 条 / 武器槽 / 元素槽 / 房间名条（透明底，按九宫格切）', font=fb17,
           fill=(236, 220, 196))
    card.alpha_composite(ui, (32, y2 + 28))

    # 右列：角色 / 怪 / 道具
    x0 = 730
    d.text((x0, 92), 'player-anime-4dir   96px   前 / 后 / 右 / 左（二次元提灯人）', font=fb17, fill=(236, 220, 196))
    card.alpha_composite(pl, (x0, 122))
    d.text((x0, 122 + pl.height + 6), 'cell 72×116 · 脚底线 y=110 · 3px #2E1C12 · 旧兜帽版 player-a2-4dir.png 留档', font=fr13,
           fill=(176, 154, 130))

    y1 = 122 + pl.height + 44
    d.text((x0, y1), 'enemy-slag-4dir   78px   前 / 后 / 右 / 左（B 熔渣兽）', font=fb17, fill=(236, 220, 196))
    card.alpha_composite(en, (x0, y1 + 30))
    d.text((x0, y1 + 30 + en.height + 6), 'cell 152×100 · 脚底线 y=92 · 横宽四足/背脊尖刺/熔渣裂口 · 侧向更宽（133px）',
           font=fr13, fill=(176, 154, 130))

    y2b = y1 + 30 + en.height + 46
    d.text((x0, y2b), 'props-a2   木箱 / 陶罐 / 骨头（透明，自带接触影）', font=fb17, fill=(236, 220, 196))
    card.alpha_composite(pr, (x0, y2b + 28))

    # 色板
    pal = [('地面', G.FLOOR_A), ('地面暗', G.FLOOR_B), ('墙顶', S.WALL_TOP), ('墙面', S.WALL_FACE),
           ('描边', OUT), ('火', G.FIRE), ('水', G.WATER), ('金', GOLD)]
    px, py = 32, 1140
    d.text((px, py - 26), '色板（与 A2 样张同一套，未新增颜色）', font=fb17, fill=(236, 220, 196))
    for i, (nm, c) in enumerate(pal):
        x = px + i * 186
        d.rounded_rectangle([x, py, x + 176, py + 52], 6, fill=c)
        d.text((x, py + 58), '%s #%02X%02X%02X' % (nm, c[0], c[1], c[2]), font=fr13,
               fill=(190, 170, 146))

    card.convert('RGB').save(os.path.join(HERE, 'contact-sheet.png'))
    print('contact-sheet', card.size)


def main():
    room_im = room()
    player_4dir()          # 旧兜帽版留档，仍生成
    automaton_4dir()       # 旧傀儡版留档，仍生成
    pl = Image.open(os.path.join(HERE, 'player-anime-4dir.png'))
    en = Image.open(os.path.join(HERE, 'enemy-slag-4dir.png'))
    pr = props()
    ic = icons()
    ui = ui_assets()
    contact_sheet(room_im, pl, en, pr, ic, ui)


if __name__ == '__main__':
    main()
