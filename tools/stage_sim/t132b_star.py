import numpy as np, sim33, t132b_lay as T
l = T.lay(G=T.G); L = 104
P = np.array([(n1, d2, n2) for n1 in range(4, 28, 2) for d2 in range(140, 261, 20) for n2 in range(15, 50)])
r = sim33.run(l, np.full(len(P), L+10), L+10+P[:, 0], A2=L+P[:, 1], B2=L+P[:, 1]+P[:, 2], L=L, maxf=1300, trace=True)
W = np.where(r['res'] == 1)[0]
base = [i for i in W if tuple(P[i]) == (12, 180, 30)][0]
print('wins', len(W), 'base fr', r['fr'][base], 'used', round(r['used'][base], 2))
X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']])
best = []
for cx in range(560, 1420, 12):
    for cy in range(30, 730, 12):
        if np.hypot(cx-T.G[0], cy-T.G[1]) < 80 or np.hypot(cx-T.BIG['p'][0], cy-T.BIG['p'][1]) < 100 or np.hypot(cx-T.BH[0], cy-T.BH[1]) < 90 or np.hypot(cx-T.GEO['p'][0], cy-T.GEO['p'][1]) < 100: continue
        hit = np.array([(np.hypot(X[:r['fr'][e]-L, e]-cx, Y[:r['fr'][e]-L, e]-cy) < 30).any() for e in W])
        k = hit.mean()
        if 0.15 <= k <= 0.35 and not hit[list(W).index(base)]:
            best.append((round(float(k), 2), cx, cy, sorted(set(P[W[hit], 2]))))
for b in best[::max(1, len(best)//30)]: print(b[:3], b[3][:3], b[3][-3:])
