# T137h 별 2: 표본 이긴 궤적 500개에서 자리 p(10px 격자)마다 별 반경(34) 안을 지난 비율 → 0.18~0.32 + 몸체 48 밖 → 고운 격자 별/WIN·띠.
import json, numpy as np, sim35, t137h_lay as Y, t137h_x as X, t137h_band as B
from scipy.spatial import cKDTree
W = np.load('_t137h_m2W.npy'); l = Y.main2(); rng = np.random.default_rng(1); ks = np.argwhere(W); ks = ks[rng.permutation(len(ks))[:500]]
P = []
for L, a_, n_ in ks:
    q = sim35.run(l, [int(L) + int(X.A2[a_])], [int(L) + int(X.A2[a_]) + int(X.N2[n_])], L=int(L), maxf=int(L) + 1500, trace=True)
    P.append(np.array([[t[0][0], t[1][0]] for t in q['tr']]))
xs, ys = np.meshgrid(np.arange(60, 1541, 10), np.arange(60, 697, 10), indexing='ij'); G = np.c_[xs.ravel(), ys.ravel()]
cnt = np.zeros(len(G))
for p in P:
    hit = np.zeros(len(G), bool)
    for idx in cKDTree(p).query_ball_point(G, 34.0):
        pass
    d, _ = cKDTree(p).query(G); cnt += d < 34
f = cnt/len(P)
bodies = [Y.G, Y.PULSAR['p'], Y.WIND['p'], Y.OH, Y.REFL['p'], Y.SHIP, Y.MAGP['p'], Y.WBELT['p']] + [t['p'] for t in Y.LAS] + list(Y.WORM)
bd = np.min([np.hypot(*(G - np.array(b)).T) for b in bodies], 0)
ok = (f >= 0.18) & (f <= 0.32) & (bd >= 50)
C = G[ok]; fs = f[ok]; print('cands', len(C))
pick = []; 
for i in np.argsort(-bd[ok]):
    if all(np.hypot(*(C[i] - q)) > 60 for q in pick): pick.append(C[i])
    if len(pick) >= 8: break
out = []
AA, NN = [g.ravel() for g in np.meshgrid(X.A2, X.N2, indexing='ij')]
for p in pick:
    ls = dict(l, star=(float(p[0]), float(p[1]))); S = []
    for L in range(240):
        o = sim35.run(ls, L + AA, L + AA + NN, L=L, maxf=L + 1500); S.append(((o['res'] == 1) & (o['got'] > 0)).reshape(len(X.A2), len(X.N2)))
    S = np.array(S); k, bl, ba, bn = B.pick(S); r = S.sum()/W.sum()
    print(tuple(p), 'star/WIN %.3f' % r, 'sol L', k[0], 'A', X.A2[k[1]], 'N', X.N2[k[2]], 'bands', bl, ba, bn, flush=True)
