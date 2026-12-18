# T137j 별 자리(t137i_star 틀, 좋은 승리 궤적이 지나는 비율 0.15~0.35, 퍼즐 구간 x < 1300만). python t137j_star.py <layout.json> L0 L1 A0 A1
import sys, json, numpy as np, sim35
l = json.load(open(sys.argv[1])); l.pop('star', None); R = sim35.STAR_R - 2
AS = np.arange(int(sys.argv[4]), int(sys.argv[5]), 3); NS = np.arange(0, 48, 2); a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
xs = np.arange(150, 1300, 12); ys = np.arange(60, 700, 12); P = np.array([(x, y) for x in xs for y in ys], float)
objs = [np.array(p["p"]) for p in l["planets"]] + [np.array(s["p"]) for s in l["sun"]] + [np.array(o['p']) for k in ('pulsar', 'turret', 'refl', 'wind', 'worm') for o in l.get(k, [])] + [np.array(l["ship"])]
P = np.array([p for p in P if min(np.hypot(*(p - o)) for o in objs) >= 70 and all(np.hypot(*(p - s['p'])) >= 260 for s in l['sun'])])
rows = []
for L in range(int(sys.argv[2]), int(sys.argv[3]), 4):
    q = sim35.run(l, L + a, L + a + n, L=L, maxf=L + 2600, trace=True)
    X = np.array([t[0] for t in q['tr']]); Y = np.array([t[1] for t in q['tr']]); res = np.asarray(q['res'])
    ok = (res == 1) & (np.asarray(q['bounces']) > 0) & (np.asarray(q['peak_heat']) > 0) & (n > 0)
    for e in np.where(ok)[0]:
        x, y = X[:, e], Y[:, e]; k = int(np.argmax(np.asarray(q['warped'])[e] * 0 + (x > 1300))) or len(x); x, y = x[:k], y[:k]
        rows.append(np.hypot(x[None, :] - P[:, 0:1], y[None, :] - P[:, 1:2]).min(1) < R)
H = np.array(rows); print('wins', len(H))
f = H.mean(0); ok = np.where((f >= 0.15) & (f <= 0.35))[0]
for j in sorted(ok, key=lambda j: abs(f[j] - 0.25))[:20]: print(tuple(P[j]), round(float(f[j]), 3))
