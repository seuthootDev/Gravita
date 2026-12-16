# 별 자리 세밀(T132i 2차): python _t132i_star10.py x0 y0 — 주변 ±30, L 여러 개
import sys, json, numpy as np, sim33
from scipy.ndimage import distance_transform_edt as edt
l = json.load(open('t132i_final.json')); x0, y0 = int(sys.argv[1]), int(sys.argv[2])
AS = np.arange(140, 262); NS = np.arange(0, 70); a, n = np.meshgrid(AS, NS, indexing='ij')
def depth(M):
    if not M.any(): return 0.0
    return float(edt(np.pad(M, 1)).max())
Ls = [0, 10, 20, 160]; Wl = {}
for L in Ls:
    l['star'] = [5000.0, 5000.0]; q = sim33.run(l, L + a.ravel(), L + a.ravel() + n.ravel(), L=L, maxf=L + 1500); Wl[L] = (q['res'] == 1).reshape(a.shape)
for dx in range(-30, 31, 10):
    for dy in range(-30, 31, 10):
        x, y = x0 + dx, y0 + dy
        if y > 720: continue
        l['star'] = [float(x), float(y)]; r = []
        for L in Ls:
            q = sim33.run(l, L + a.ravel(), L + a.ravel() + n.ravel(), L=L, maxf=L + 1500); W = Wl[L]; g = q['got'].reshape(a.shape) & W
            r.append((round(g.sum()/max(1, W.sum()), 2), round(depth(W & ~g), 1), round(depth(g), 1)))
        print((x, y), 'min db', min(t[1] for t in r), 'min ds', min(t[2] for t in r), r, flush=True)
