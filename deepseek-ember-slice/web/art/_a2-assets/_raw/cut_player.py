# -*- coding: utf-8 -*-
"""提灯人四向：白底抠图 → 切四格 → 统一 96px 高 → 3px 描边 #2E1C12 + 接触影"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
CELL_W, CELL_H, FEET = 72, 116, 110
BODY_H = 96
OUTLINE = (46, 28, 18)


def white_to_alpha(im, tol=26):
    a = np.asarray(im.convert('RGB')).astype(np.int16)
    d = 255 - a.min(axis=2)
    alpha = np.clip((d - tol) * 12, 0, 255).astype(np.uint8)
    return Image.fromarray(np.dstack([np.asarray(im.convert('RGB')), alpha]), 'RGBA')


def runs(alpha, want=4):
    """四格靠得近，按「等分位置附近的最低谷」切，而不是找空隙。"""
    col = alpha.sum(axis=0).astype(float)
    W = len(col)
    cuts = [0]
    for k in range(1, want):
        c = W * k / want
        lo, hi = int(c - W * 0.06), int(c + W * 0.06)
        seg = col[lo:hi]
        cuts.append(lo + int(np.argmin(seg)))
    cuts.append(W)
    return [(cuts[i], cuts[i + 1]) for i in range(want)]


def trim(im):
    return im.crop(im.split()[3].getbbox())


def outline(im, px=3, color=OUTLINE):
    a = im.split()[3].filter(ImageFilter.MaxFilter(px * 2 + 1))
    layer = Image.new('RGBA', im.size, color + (255,))
    layer.putalpha(a)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.alpha_composite(layer)
    out.alpha_composite(im)
    return out


def main():
    raw = Image.open(os.path.join(HERE, 'raw_player4.png')).convert('RGB')
    W, H = raw.size
    ImageDraw.Draw(raw).rectangle([int(W * 0.84), int(H * 0.92), W, H], fill=(255, 255, 255))
    im = white_to_alpha(raw)
    rs = runs(np.asarray(im.split()[3]))
    print('runs', rs)

    cell = Image.new('RGBA', (CELL_W * 4, CELL_H), (0, 0, 0, 0))
    for i, (x0, x1) in enumerate(rs):
        part = trim(im.crop((x0, 0, x1, im.height)))
        k = BODY_H / part.height
        w, h = max(1, int(round(part.width * k))), BODY_H
        if w > CELL_W - 6:
            k = (CELL_W - 6) / part.width
            w, h = CELL_W - 6, max(1, int(round(part.height * k)))
        part = outline(part.resize((w, h), Image.LANCZOS), 3)

        cx = i * CELL_W + CELL_W // 2
        px = cx - part.width // 2
        py = FEET - (part.height - 3)

        sh = Image.new('RGBA', (CELL_W * 4, CELL_H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([cx - w * 0.34, FEET - 3, cx + w * 0.34, FEET + 3],
                                   fill=(72, 46, 30, 92))
        cell.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2)))
        cell.alpha_composite(part, (px, py))
        print(i, 'w', w, 'h', h)

    p = os.path.join(OUT, 'player-anime-4dir.png')
    cell.save(p)
    print('saved', p, cell.size)

    bg = Image.new('RGB', (CELL_W * 4, CELL_H), (206, 156, 96))
    bg.paste(cell, (0, 0), cell)
    bg.resize((CELL_W * 8, CELL_H * 2), Image.NEAREST).save(
        os.path.join(HERE, 'preview_player_x2.png'))


if __name__ == '__main__':
    main()
