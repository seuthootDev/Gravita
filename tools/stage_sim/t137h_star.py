# T137h 별: 본 맵 2 이긴 칸 표본 궤적의 칸 빈도 → 기본 해법이 안 지나는 칸 중 빈도 12~40% → 후보마다 고운 격자 별/WIN과 별 해법 축 띠.
import sys, json, numpy as np, sim35, t137h_lay as Y, t137h_x as X, t137h_band as B
W = np.load('_t137h_m2W.npy'); l = Y.main2(); rng = np.random.default_rng(0); ks = np.argwhere(W); ks = ks[rng.permutation(len(ks))[:500]]
def tr(L, a, n):
    q = sim35.run(l, [L + a], [L + a + n], L=L, maxf=L + 1500, trace=True); return np.array([[t[0][0], t[1][0]] for t in q['tr']])
C = 20; H = {}
for L, a_, n_ in ks:
    P = tr(int(L), int(X.A2[a_]), int(X.N2[n_])); cells = set(map(tuple, (P//C).astype(int)))
    for c in cells: H[c] = H.get(c, 0) + 1
Pb = tr(Y.LAUNCH, Y.SOL[0] - Y.LAUNCH, Y.SOL[1] - Y.SOL[0])
bodies = [Y.G, Y.PULSAR['p'], Y.WIND['p'], Y.OH, Y.REFL['p'], Y.SHIP, Y.MAGP['p'], Y.WBELT['p']] + [t['p'] for t in Y.LAS] + list(Y.WORM)
cand = []
for (i, j), v in H.items():
    p = np.array([(i + .5)*C, (j + .5)*C]); f = v/len(ks)
    if not (0.03 <= f <= 0.30) or not (60 < p[0] < 1540 and 60 < p[1] < 696): continue
    if np.hypot(*(Pb - p).T).min() < 34 or min(np.hypot(*(p - np.array(b))) for b in bodies) < 48: continue
    cand.append((round(f, 3), tuple(float(x) for x in p)))
cand.sort(reverse=True); print(len(cand), cand[:12], flush=True)
out = []
for f, p in cand[:: max(1, len(cand)//10)][:10]:
    ls = dict(l, star=p); A = X.A2; N = X.N2; AA, NN = [g.ravel() for g in np.meshgrid(A, N, indexing='ij')]; S = []
    for L in range(240):
        o = sim35.run(ls, L + AA, L + AA + NN, L=L, maxf=L + 1500); S.append(((o['res'] == 1) & (o['got'] > 0)).reshape(len(A), len(N)))
    S = np.array(S); k, bl, ba, bn = B.pick(S); r = S.sum()/W.sum()
    print(p, 'star/WIN %.3f' % r, 'sol L', k[0], 'A', A[k[1]], 'N', N[k[2]], 'bands', bl, ba, bn, flush=True); out.append((p, r, int(k[0]), int(A[k[1]]), int(N[k[2]]), bl, ba, bn))
json.dump(out, open('_t137h_star.json', 'w'))
