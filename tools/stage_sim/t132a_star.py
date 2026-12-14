import numpy as np, sim33, t132a_lay as T
L = 115
l = T.lay(G=T.G)
P = np.array([(n1, n2) for n1 in range(3, 14) for n2 in range(25, 60)])
b = sim33.run(l, np.full(len(P), L + 30), L + 30 + P[:, 0], L=L, maxf=1000)['board_f']
st = b + 30
r = sim33.run(l, np.full(len(P), L + 30), L + 30 + P[:, 0], A2=st, B2=st + P[:, 1], L=L, maxf=1500, trace=True)
W = np.where(r['res'] == 1)[0]
base = [i for i in W if P[i, 0] == 7 and P[i, 1] == 39][0]
print('wins', len(W), 'base fr', r['fr'][base], 'board', b[base], 'used', r['used'][base])
Tn = len(r['tr']); X = np.array([r['tr'][t][0] for t in range(Tn)]); Y = np.array([r['tr'][t][1] for t in range(Tn)])
best = []
for cx in range(700, 1420, 12):
    for cy in range(30, 730, 12):
        if np.hypot(cx - T.G[0], cy - T.G[1]) < 90 or np.hypot(cx - T.BIG['p'][0], cy - T.BIG['p'][1]) < 110: continue
        hit = []
        for e in W:
            f = r['fr'][e]
            d = np.hypot(X[L:f, e] - cx, Y[L:f, e] - cy)
            hit.append((d < 30).any())
        hit = np.array(hit)
        k = hit.mean()
        if 0.15 <= k <= 0.35 and not hit[list(W).index(base)]:
            best.append((round(float(k), 2), cx, cy, sorted(set(P[W[hit], 1]))[:3], sorted(set(P[W[hit], 1]))[-3:]))
best.sort(key=lambda t: -abs(np.corrcoef([0],[0])[0,0]) if False else 0)
for b_ in best[::max(1, len(best)//25)]: print(b_)
