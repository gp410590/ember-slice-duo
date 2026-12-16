import io
p = r'C:\Users\MECHREVO\Documents\deepseek-harness\default-workspace\games\elemental\art\_a2-assets\_raw\cut_player.py'
s = io.open(p, encoding='utf-8').read()

start = s.index("def runs(alpha, want=4, min_gap=14):")
end = s.index("def trim(im):")
new = '''def runs(alpha, want=4):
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


'''
s = s[:start] + new + s[end:]
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('ok')
