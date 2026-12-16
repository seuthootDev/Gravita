# 별 자리(T132i 2차): 엔진과 맞는 본 띠(A <= 246)만 써서 기본·별 띠 둘 다 두꺼운 자리. python _t132i_star11.py
import json, numpy as np, sim33, time
from scipy.ndimage import distance_transform_edt as edt
l = json.load(open('t132i_final.json')); L = 10
AS = np.arange(140, 247); NS = np.arange(0, 70); a, n = np.meshgrid(AS, NS, indexing='ij')
def depth(M):
    if not M.any(): return 0.0, None
    D = edt(np.pad(M, 1))[1:-1, 1:-1]; j = np.unravel_index(np.argmax(D), D.shape); return round(float(D[j]), 1), (int(AS[j[0]]), int(NS[j[1]]))
l['star'] = [5000.0, 5000.0]; q0 = sim33.run(l, L + a.ravel(), L + a.ravel() + n.ravel(), L=L, maxf=L + 1500)
W = (q0['res'] == 1).reshape(a.shape); print('W', int(W.sum()), depth(W))
out = []; t0 = time.time()
for x in range(500, 1560, 20):
    for y in range(50, 720, 20):
        if min(np.hypot(x - p['p'][0], y - p['p'][1]) for p in l['planets']) < 80 or np.hypot(x - 1447, y - 271) < 70: continue
        l['star'] = [float(x), float(y)]; q = sim33.run(l, L + a.ravel(), L + a.ravel() + n.ravel(), L=L, maxf=L + 1500)
        g = q['got'].reshape(a.shape) & W; f = g.sum()/max(1, W.sum())
        if 0.12 <= f <= 0.45:
            db, pb = depth(W & ~g); ds, ps = depth(g); out.append((min(db, ds), round(f, 2), (x, y), db, pb, ds, ps))
    if time.time() - t0 > 260: print('cut x', x); break
out.sort(reverse=True)
for o in out[:15]: print(o)
