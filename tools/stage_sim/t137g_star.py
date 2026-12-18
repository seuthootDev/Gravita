# T137g 별 자리(t137f_star 틀): L 몇 개 × 고운 (A, N) 이긴 궤적 → 후보 자리마다 별 비율(0.15~0.35)과 별·기본 칸 수. python t137f_star.py <layout.json> L0 L1 A0 A1
import sys, json, numpy as np, sim35, t137g_g as S
l = json.load(open(sys.argv[1])); l.pop('star', None); G0 = np.array(l['G']); R = sim35.STAR_R - 2
AS = np.arange(int(sys.argv[4]), int(sys.argv[5]), 4); NS = np.arange(0, 36, 2); a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
xs = np.arange(200, 1500, 12); ys = np.arange(60, 700, 12); P = np.array([(x, y) for x in xs for y in ys], float)
objs = [np.array(p['p']) for p in l['planets']] + [np.array(t['p']) for t in l['turret']] + [np.array(b) for b in l["bh"]] + [G0, np.array(l["ship"])]
P = np.array([p for p in P if min(np.hypot(*(p - o)) for o in objs) >= 70])
rows = []
for L in range(int(sys.argv[2]), int(sys.argv[3]), 24):
    q = sim35.run(l, L + a, L + a + n, L=L, maxf=L + 1200, trace=True)
    X = np.array([t[0] for t in q['tr']]); Y = np.array([t[1] for t in q['tr']]); res = np.asarray(q['res']); gf = np.asarray(q["cloud_f"]); wf = np.asarray(q['wind_f'])
    for e in np.where((res == 1) & (gf > 0) & (wf > 0) & (n > 0))[0]:
        x, y = X[:, e], Y[:, e]; k = int(np.argmax(np.hypot(x - G0[0], y - G0[1]) < 40)) or len(x); x, y = x[:k], y[:k]
        rows.append(np.hypot(x[None, :] - P[:, 0:1], y[None, :] - P[:, 1:2]).min(1) < R)
H = np.array(rows); print('wins', len(H))
f = H.mean(0); ok = np.where((f >= 0.15) & (f <= 0.35))[0]
sc = sorted(ok, key=lambda j: -min(H[:, j].sum(), (~H[:, j]).sum()))
for j in sc[:1]: pass
# 별이 길 가운데(기본 길에서 떨어진 쪽)인 자리: 비율 0.2~0.3 가운데 고르게 몇 개
for j in sorted(ok, key=lambda j: abs(f[j] - 0.25))[:15]: print(tuple(P[j]), round(float(f[j]), 3))
