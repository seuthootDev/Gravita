# T147e 별 자리: 이긴 궤적 위 점(웜홀 앞), 기본 해법 길에서 40~110, 별/WIN 0.15~0.35, 별 해법 조작 띠. python t147e_star.py
import numpy as np, t147e_g as g, t147e_lay as LY, t147e_fine as f
l = f.l; X = f.X; w = f.w & (f.W == 1); i, j = np.where(w); r = np.random.default_rng(2)
def path(S): t = g.xy(l, S, 1700)[1][:, :2]; k = np.where(np.hypot(*np.diff(t, axis=0).T) > 100)[0]; return t[:k[0]+1] if len(k) else t
P0 = path(LY.SOL); obj = np.array([q['p'] for q in l['planets']] + [q['p'] for q in l['storm']]); C = []
for q in r.permutation(len(i))[:150]:
    t = path([int(X[0][i[q]])] + [int(x[j[q]]) for x in X[1:]])
    for p in t[60::12]:
        d = np.hypot(*(P0 - p).T).min()
        if 42 < d < 130 and 560 < p[0] < 1420 and 60 < p[1] < 700 and np.hypot(*(obj - p).T).min() > 88: C.append(p)
C = np.array(C); keep = []
for q in r.permutation(len(C)):
    if all(np.hypot(*(C[q] - k)) > 26 for k in keep): keep.append(C[q])
print('cands', len(C), len(keep)); out = []
for c in keep[:26]:
    lc = dict(l, star=g.rd(c)); Q = g.F.run(lc, *[v for v in (X[0][i], X[1][j], X[2][j], X[3][j], X[4][j])], maxf=1700); s = (Q['res'] == 1) & Q['got']; ra = s.sum()/w.sum()
    if .13 < ra < .37:
        V = np.stack([X[0][i], X[1][j], X[2][j], X[3][j], X[4][j]], 1)[s]; n = np.array([(np.abs(V - v) <= (20, 9, 5, 9, 6)).all(1).sum() for v in V]); best = (0,)
        F0 = g.F.run
        def rs(*a, **k): o = F0(*a, **k); o['res'] = np.where((o['res'] == 1) & o['got'], 1, 0); return o
        g.F.run = rs
        for q in np.argsort(-n)[:14]: b = g.bands(lc, V[q].tolist(), tank=48, maxf=1700); best = max(best, (min(b), sum(b), b, V[q].tolist()))
        g.F.run = F0; out.append((best[0], round(float(ra), 3), g.rd(c), best[1:], len(set(V[:, 0].tolist()))))
for o in sorted(out, reverse=True)[:8]: print(o)
