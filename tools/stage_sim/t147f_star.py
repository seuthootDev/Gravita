# T147f 별 자리: 승리 길이 갈라지는 x 890~1110 격자, 기본 해법 길에서 48 넘게, 별/WIN 0.15~0.35, 별 해법 조작 띠. python t147f_star.py
import numpy as np, t147f_g as g, t147f_lay as LY, t147f_fine as f
l = f.l; i, j = np.where(f.w); V = f.V_(f.X, i, j); r = np.random.default_rng(2)
def path(S): return g.xy(l, S, f.MF)[1][:, :2]
P0 = path(LY.SOL); keep = [np.array((x, y)) for x in range(890, 1110, 15) for y in range(430, 530, 9) if np.hypot(*(P0 - (x, y)).T).min() > 48]
out = []
for c in keep:
    lc = dict(l, star=g.rd(c)); Q = g.F.run(g.full(lc), *V.T, maxf=f.MF); s = (Q['res'] == 1) & Q['got']; ra = s.sum()/len(V)
    if .14 < ra < .36:
        U = V[s]; n = np.array([(np.abs(U - v) <= (20, 9, 5, 9, 6)).all(1).sum() for v in U]); best = (0,)
        for q in np.argsort(-n)[:14]: b = g.bands(lc, U[q].tolist(), f.MF, got=True); best = max(best, (min(b), sum(b), b, U[q].tolist()))
        out.append((best[0], round(float(ra), 3), g.rd(c), best[1:], len(set(U[:, 0].tolist()))))
for o in sorted(out, reverse=True)[:8]: print(o)
