import sys, numpy as np, t132b_lay as T
d = np.load('_t132b_H.npz'); H = d['H']; P = d['P']; CS = 20
Ls = sorted(set(P[:, 0])); out = []
for cy in range(H.shape[0]):
    for cx in range(H.shape[1]):
        w = H[cy, cx]
        if w.sum() < 5: continue
        x, y = cx*CS + 10, cy*CS + 10
        if x < 300: continue
        if np.hypot(x - T.BH[0], y - T.BH[1]) < 120 or (T.BIG and np.hypot(x - T.BIG['p'][0], y - T.BIG['p'][1]) < 120): continue
        Q = P[w]
        if (Q[:, 3] == 0).any(): continue
        lf = len(set(Q[:, 0])) / len(Ls)
        if not (0.25 <= lf <= 0.75): continue
        n2min, n2max = Q[:, 3].min(), Q[:, 3].max()
        if n2max >= 84 or n2min < 8: continue
        # N1 판단: 이기는 L마다 N1 몇 개
        n1f = np.mean([len(set(Q[Q[:, 0] == L, 1])) for L in set(Q[:, 0])]) / 11
        out.append((round(lf, 2), round(n1f, 2), n2min, n2max, int(w.sum()), x, y))
out.sort(key=lambda t: (t[1], -t[4]))
print(len(out))
for o in out[:40]: print(o)
