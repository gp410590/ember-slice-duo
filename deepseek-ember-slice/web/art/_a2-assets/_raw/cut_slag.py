# -*- coding: utf-8 -*-
"""熔渣兽四向：白底抠图 → 按列投影切四格 → 统一 78px 高 → 3px 描边 + 接触影 → 400x96"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
CELL_W, CELL_H, FEET = 152, 100, 92
BODY_H = 78
OUTLINE = (46, 28, 18)


def white_to_alpha(im, tol=30):
    a = np.asarray(im.convert('RGB')).astype(np.int16)
    d = 255 - a.min(axis=2)                      # 离白多远
    alpha = np.clip((d - tol) * 12, 0, 255).astype(np.uint8)
    out = np.dstack([np.asarray(im.convert('RGB')), alpha])
    return Image.fromarray(out, 'RGBA')


def column_runs(alpha, want=4, min_gap=12):
    col = alpha.sum(axis=0)
    on = col > 60
    runs, start = [], None
    for x, v in enumerate(on):
        if v and start is None:
            start = x
        elif not v and start is not None:
            runs.append((start, x))
            start = None
    if start is not None:
        runs.append((start, len(on)))
    # 合并间隔很小的碎片
    merged = [runs[0]] if runs else []
    for a, b in runs[1:]:
        if a - merged[-1][1] < min_gap:
            merged[-1] = (merged[-1][0], b)
        else:
            merged.append((a, b))
    merged.sort(key=lambda r: r[1] - r[0], reverse=True)
    merged = sorted(merged[:want])
    return merged


def trim(im):
    bbox = im.split()[3].getbbox()
    return im.crop(bbox)


def outline(im, px=3, color=OUTLINE):
    a = im.split()[3]
    grow = a.filter(ImageFilter.MaxFilter(px * 2 + 1))
    layer = Image.new('RGBA', im.size, color + (255,))
    layer.putalpha(grow)
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    out.alpha_composite(layer)
    out.alpha_composite(im)
    return out


def main():
    raw = Image.open(os.path.join(HERE, 'raw_slag4.png')).convert('RGB')
    # 先抹掉右下角水印，否则会被算进第 4 格
    W, H = raw.size
    ImageDraw.Draw(raw).rectangle([int(W*0.82), int(H*0.88), W, H], fill=(255, 255, 255))
    im = white_to_alpha(raw)
    a = np.asarray(im.split()[3])
    runs = column_runs(a, 4)
    print('runs', runs)
    cell = Image.new('RGBA', (CELL_W * 4, CELL_H), (0, 0, 0, 0))
    names = ['front', 'back', 'right', 'left']
    for i, (x0, x1) in enumerate(runs):
        part = im.crop((x0, 0, x1, im.height))
        part = trim(part)
        k = BODY_H / part.height
        w = max(1, int(round(part.width * k)))
        if w > CELL_W - 6:                       # 太长就按宽收
            k = (CELL_W - 6) / part.width
            w = CELL_W - 6
        h = max(1, int(round(part.height * k)))
        part = part.resize((w, h), Image.LANCZOS)
        part = outline(part, 3)
        # 贴到格子里：先画接触影，再贴角色（顺序反了影子会盖住脚）
        cx = i * CELL_W + CELL_W // 2
        px = cx - part.width // 2
        py = FEET - (part.height - 3)

        sh = Image.new('RGBA', (CELL_W * 4, CELL_H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.ellipse([cx - w * 0.40, FEET - 3, cx + w * 0.40, FEET + 3],
                   fill=(72, 46, 30, 96))
        cell.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2)))
        cell.alpha_composite(part, (px, py))
        print(names[i], 'w', w, 'h', h, '-> cell', i)

    p = os.path.join(OUT, 'enemy-slag-4dir.png')
    cell.save(p)
    print('saved', p, cell.size)
    # 预览
    bg = Image.new('RGB', (CELL_W * 4, CELL_H), (206, 156, 96))
    bg.paste(cell, (0, 0), cell)
    bg.resize((CELL_W * 8, CELL_H * 2), Image.NEAREST).save(
        os.path.join(HERE, 'preview_slag_x2.png'))


if __name__ == '__main__':
    main()
