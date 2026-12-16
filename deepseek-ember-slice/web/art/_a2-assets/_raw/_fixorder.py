import io
p = r'C:\Users\MECHREVO\Documents\deepseek-harness\default-workspace\games\elemental\art\_a2-assets\_raw\cut_slag.py'
s = io.open(p, encoding='utf-8').read()

start = s.index("        # 贴到格子里")
end = s.index("        print(names[i]")
new = '''        # 贴到格子里：先画接触影，再贴角色（顺序反了影子会盖住脚）
        cx = i * CELL_W + CELL_W // 2
        px = cx - part.width // 2
        py = FEET - (part.height - 3)

        sh = Image.new('RGBA', (CELL_W * 4, CELL_H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.ellipse([cx - w * 0.40, FEET - 3, cx + w * 0.40, FEET + 3],
                   fill=(72, 46, 30, 96))
        cell.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2)))
        cell.alpha_composite(part, (px, py))
'''
s = s[:start] + new + s[end:]
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('patched')
