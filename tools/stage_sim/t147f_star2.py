# T147f 별 해법: 별 자리 몇 곳마다 L=100에서 촘촘히 표본 → 밀기 2 시작 띠(길이 고정)까지 넓은 해법. python t147f_star2.py
import numpy as np, t147f_g as g, t147f_fine as f, t147f_star as st
l = f.l; r = np.random.default_rng(4); N = 500000; A = np.stack([np.full(N, 100), r.integers(4, 95, N), r.integers(5, 25, N), r.integers(0, 70, N), r.integers(3, 25, N)], 1)
w = g.F.run(g.full(l), *A.T, maxf=700)['res'] == 1; A = A[w]; A = A[A[:, 3] >= 4]; print('wins', len(A))
for c in [(1175, 499), (1190, 499), (1190, 497), (1205, 500), (1220, 502), (1240, 503), (1240, 501)]:
    lc = dict(l, star=tuple(map(float, c))); Q = g.F.run(g.full(lc), *f.V_(f.X, *np.where(f.w)).T, maxf=f.MF); ra = Q['got'].mean(); q = g.F.run(g.full(lc), *A.T, maxf=700); U = A[q['got'] & (q['res'] == 1)]
    if len(U) < 20 or not .15 < ra < .352: continue
    n = np.array([((np.abs(U - v) <= (0, 5, 2, 7, 0)).all(1)).sum() for v in U]); o = []
    for k in np.argsort(-n)[:120]:
        S = U[k].tolist(); gb, sd = st.gapband(lc, S)
        if gb >= 7 and sd >= 2: b = g.bands(lc, S, f.MF, got=True); b[3] = gb; o.append((min(b), sd, sum(b), b, S))
    print(c, round(float(ra), 3), len(U), sorted(o, reverse=True)[:4], flush=True)
