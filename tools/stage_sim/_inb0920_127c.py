import numpy as np, t147g_g as g, t147g_lay as LY, sys
l = LY.base(); X = g.samples(l, LY.SOL, 24000, 3, 15); w0 = g.res(l, X, maxf=1200) == 1
lj = g.off(l, 'wind', 0); lj['wind'][0]['strong'] = False
w1 = g.res(lj, X, maxf=1200) == 1; o = w1 & ~w0; V = g.wins(X, o)
print('Lwin', w0.any(1).mean(), w1.any(1).mean(), 'idle with item', g.idle(lj, 3), flush=True)
for b in g.pick(lj, V, 30, 400)[:3]:
    q = g.go(l, b[2])[0]; qi = g.go(lj, b[2])[0]
    print('ITEM', b[1], b[2], 'abs', g.absS(lj, b[2]), 'used', qi['used'].round(3), 'fr', qi['fr'], 'without', q['res'], flush=True)
