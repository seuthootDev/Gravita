# T142e 진입 원 고르기 2: 거친 격자 모든 칸 궤적(진입 원은 상한이 같아 물리 무관) → 원(중심·반경)마다 진입 → Goal 비율·이긴 칸 덮음
import numpy as np, sim36, t142e_g as g, t142e_lay as t
l = t.base(); l.pop('fin'); st = (6, 4, 2)
LS = np.arange(0, 180, st[0]); AS = np.arange(0, 150, st[1]); NS = np.arange(0, g.nmax(l) + 1, st[2])
a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
P = []; R = []; S = []
for L in LS:
    q = sim36.run(l, L + a, L + a + n, L=int(L), maxf=int(L) + 1300, trace=True)
    X = np.array([t_[0] for t_ in q['tr']]); Y = np.array([t_[1] for t_ in q['tr']])
    m = (np.abs(X - 1250) < 200) & (np.abs(Y - 420) < 200)
    keep = np.where(m.any(0))[0]
    for j in keep:
        k = int(q['fr'][j]) - L if q['res'][j] else len(X); P.append(np.stack([X[:k, j], Y[:k, j]], 1)[::1]); R.append(int(q['res'][j])); S.append(L + a[j] + n[j] - 0)
R = np.array(R); print('plays near', len(R), 'wins', (R == 1).sum(), flush=True)
best = []
for cx in range(1150, 1421, 10):
    for cy in range(320, 561, 10):
        c = np.array([cx, cy]); dmin = np.array([np.min(np.hypot(*(p - c).T)) if len(p) else 1e9 for p in P])
        for rr in range(30, 101, 10):
            ent = dmin < rr
            if not ent.any(): continue
            cov = (ent & (R == 1)).sum()/max((R == 1).sum(), 1); rat = (ent & (R == 1)).sum()/ent.sum()
            if cov >= 0.85: best.append((round(rat, 3), round(cov, 3), cx, cy, rr, int(ent.sum())))
best.sort(key=lambda b: (-(b[0] + 0.5*b[1]),))
for b in best[:12]: print(b)
