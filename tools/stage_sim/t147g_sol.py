# T147g 별 해법 다듬기 + 아이템(거대 플레어 능력 무효) 해법. python t147g_sol.py
import numpy as np, t147g_g as g, t147g_lay as LY
l = LY.base(); r = np.random.default_rng(0); S0 = np.array([800, 216, 18, 0, 0, 52, 28]); X = g.samples(l, LY.SOL, 72000, 3, 15); V = g.wins(X, g.res(l, X, maxf=1200) == 1); R = []
for c in [(x, y) for x in (888, 896, 904) for y in (418, 420, 422)]:
    lc = dict(l, star=(float(c[0]), float(c[1]))); ra = float(g.go(lc, V.T, 1200)[0]['got'].mean())
    if ra > .355: continue
    B = []
    for _ in range(70):
        S = S0 + np.r_[r.integers(-8, 9), r.integers(-6, 9), r.integers(-5, 6), 0, 0, r.integers(-10, 11), 0]; b = g.bands(lc, S.tolist(), got=True); B.append((min(b), sum(b), b, S.tolist()))
    R.append((*max(B), c, round(ra, 3)))
print('STAR', *sorted(R, reverse=True)[:4], sep='\n ', flush=True)
lj = g.off(l, 'planets', 1); w0 = g.res(l, X, maxf=1200) == 1; w1 = g.res(lj, X, maxf=1200) == 1; closed = w1.any(1) & ~w0.any(1); print('opened L', X[0][closed].tolist(), 'Lw', w0.any(1).mean(), w1.any(1).mean()); w1[~closed] = False
if closed.any():
    for b in g.pick(lj, g.wins(X, w1), 40, 400)[:3]: q = g.go(l, b[2])[0]; print('ITEM', b[1:], 'used', g.go(lj, b[2])[0]['used'].round(2), 'without', q['res'], q['fr'])
print('SOL', g.bands(l, LY.SOL), g.go(l, LY.SOL)[0]['used'], g.absS(l, LY.SOL))
