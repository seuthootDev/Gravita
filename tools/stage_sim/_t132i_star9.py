# 별 자리 다시 고르기(T132i 2차): 별 없는 기본 띠와 별 띠 모두 두꺼운 자리. python _t132i_star9.py
import json, numpy as np, sim33, time
from scipy.ndimage import distance_transform_edt as edt
l = json.load(open('t132i_final.json')); L = 10
AS = np.arange(140, 262); NS = np.arange(0, 70); a, n = np.meshgrid(AS, NS, indexing='ij')
def depth(M):
    if not M.any(): return 0, None
    D = edt(np.pad(M, 1)); D = D[1:-1, 1:-1]; j = np.unravel_index(np.argmax(D), D.shape); return float(D[j]), (int(AS[j[0]]), int(NS[j[1]]))
# 승리 궤적 점들로 후보 만들기
l['star'] = [5000.0, 5000.0]; q0 = sim33.run(l, L + a.ravel(), L + a.ravel() + n.ravel(), L=L, maxf=L + 1500)
W = (q0['res'] == 1).reshape(a.shape); print('W', int(W.sum()), depth(W))
t0 = time.time(); out = []
for x in range(1000, 1560, 30):
    for y in range(60, 720, 30):
        if np.hypot(x - 1372, y - 339) < 150 or np.hypot(x - 1447, y - 271) < 70 or np.hypot(x - 1095, y - 634) < 90: continue
        l['star'] = [float(x), float(y)]; q = sim33.run(l, L + a.ravel(), L + a.ravel() + n.ravel(), L=L, maxf=L + 1500)
        g = q['got'].reshape(a.shape) & W; f = g.sum()/max(1, W.sum())
        if 0.12 <= f <= 0.4:
            db, pb = depth(W & ~g); ds, ps = depth(g); out.append((min(db, ds), round(f, 2), (x, y), db, pb, ds, ps))
    if time.time() - t0 > 250: print('time cut at x', x); break
out.sort(reverse=True)
for o in out[:15]: print(o)
