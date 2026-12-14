# INBOX 93: 출구 뒤 별 자리 훑기 — 기본 (n0 a n1) 고정, L × c × n2 격자에서 별/WIN 비율과 n2 띠(별+WIN), 기본 해법이 별을 안 먹는지
import sys, time, numpy as np, t93fix2_win as Wn
src = open('t93fix2_grid.py', encoding='utf-8').read(); exec('def runs' + src.split('def runs')[1].split('R = ')[0])
Wn.setup(); t0 = time.time(); B = dict(L=258, n0=21, a=243, n1=27, c=0, n2=15)
Ls = np.arange(234, 270, 4); Cs = np.arange(-24, 4, 4); N2 = np.arange(10, 61)
L, c, n2 = (v.ravel() for v in np.meshgrid(Ls, Cs, N2, indexing='ij'))
x0, x1, y0, y1, st = map(int, sys.argv[1:6]); res = []
for sx in range(x0, x1+1, st):
    for sy in range(y0, y1+1, st):
        if time.time()-t0 > 260: break
        s = (sx, sy)
        if Wn.play(**B, star=s)['got'][0]: continue
        o = Wn.play(L, 21, 243, 27, c, n2, star=s); w = (o['res'] == 1) & (o['warped'] == 1); g = w & (o['got'] > 0)
        if not g.any(): continue
        G = g.reshape(len(Ls), len(Cs), len(N2)); R = runs(G, 2); ratio = g.sum()/max(w.sum(), 1)
        res.append((int(R.max()), round(float(ratio), 2), s)); 
res = [r for r in res if 0.15 <= r[1] <= 0.35]; res.sort(reverse=True); print(res[:12], round(time.time()-t0))
