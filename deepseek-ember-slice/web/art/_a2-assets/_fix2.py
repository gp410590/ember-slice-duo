import io
p = r'C:\Users\MECHREVO\Documents\deepseek-harness\default-workspace\games\elemental\art\_a2-assets\_gen.py'
s = io.open(p, encoding='utf-8').read()

# 傀儡：链子往内收一点、细胞放宽，链从肩下开始挂
s = s.replace("        bx = cx + sx * 38", "        bx = cx + sx * 36")
s = s.replace("            cy = ty0 - 4 + j * 11", "            cy = ty0 + 2 + j * 11")
s = s.replace("    CW, CHH, FEET = 92, 96, 92", "    CW, CHH, FEET = 100, 96, 92")

# 接触表重排
start = s.index("def contact_sheet(")
end = s.index("def main():")
new = '''def contact_sheet(room_im, pl, en, pr, ic, ui):
    SW, SH = 1560, 1180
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
    d.text((x0, 92), 'player-a2-4dir   96px   前 / 后 / 右 / 左', font=fb17, fill=(236, 220, 196))
    card.alpha_composite(pl, (x0, 122))
    d.text((x0, 122 + pl.height + 6), 'cell 106×116 · 脚底线 y=110 · 3px #2E1C12', font=fr13,
           fill=(176, 154, 130))

    y1 = 122 + pl.height + 44
    d.text((x0, y1), 'enemy-automaton-4dir   78px   前 / 后 / 右 / 左', font=fb17, fill=(236, 220, 196))
    card.alpha_composite(en, (x0, y1 + 30))
    d.text((x0, y1 + 30 + en.height + 6), 'cell 100×96 · 脚底线 y=92 · 方肩/铁面/大方形钳/垂链离身 6px',
           font=fr13, fill=(176, 154, 130))

    y2b = y1 + 30 + en.height + 46
    d.text((x0, y2b), 'props-a2   木箱 / 陶罐 / 骨头（透明，自带接触影）', font=fb17, fill=(236, 220, 196))
    card.alpha_composite(pr, (x0, y2b + 28))

    # 色板
    pal = [('地面', G.FLOOR_A), ('地面暗', G.FLOOR_B), ('墙顶', S.WALL_TOP), ('墙面', S.WALL_FACE),
           ('描边', OUT), ('火', G.FIRE), ('水', G.WATER), ('金', GOLD)]
    px, py = 32, 1064
    d.text((px, py - 26), '色板（与 A2 样张同一套，未新增颜色）', font=fb17, fill=(236, 220, 196))
    for i, (nm, c) in enumerate(pal):
        x = px + i * 186
        d.rounded_rectangle([x, py, x + 176, py + 52], 6, fill=c)
        d.text((x, py + 58), '%s #%02X%02X%02X' % (nm, c[0], c[1], c[2]), font=fr13,
               fill=(190, 170, 146))

    card.convert('RGB').save(os.path.join(HERE, 'contact-sheet.png'))
    print('contact-sheet', card.size)


'''
s = s[:start] + new + s[end:]
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('patched')
