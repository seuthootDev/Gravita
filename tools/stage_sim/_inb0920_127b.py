# 127: 다른 아이템·대상으로 아이템 해법 찾기(배치 그대로). 대상마다 아이템만 이기는 표본 수.
import numpy as np, t147g_g as g, t147g_lay as LY, sys
l = LY.base(); X = g.samples(l, LY.SOL, int(sys.argv[1]), 3, 15); w0 = g.res(l, X, maxf=1200) == 1
C = [('planets', 0, 'ability_off'), ('planets', 2, 'ability_off'), ('wind', 0, 'ability_off'), ('turret', 0, 'ability_off')] + \
    [('planets', i, it) for i in range(4) for it in ('gravity_down', 'gravity_up', 'gravity_off', 'gravity_invert')]
best = None
for k, i, it in C:
    lj = g.off(l, k, i, it); w1 = g.res(lj, X, maxf=1200) == 1; o = w1 & ~w0
    print(k, i, it, 'Lwin', round(w1.any(1).mean(), 3), 'item-only', int(o.sum()), flush=True)
    if o.sum() and (best is None or o.sum() > best[0]): best = (int(o.sum()), k, i, it, g.wins(X, o))
if best:
    n, k, i, it, V = best; lj = g.off(l, k, i, it)
    for b in g.pick(lj, V, 24, 300)[:2]:
        q = g.go(l, b[2])[0]; qi = g.go(lj, b[2])[0]
        print('ITEM', k, i, it, b[1], b[2], 'abs', g.absS(lj, b[2]), 'used', qi['used'].round(3), 'without', q['res'], flush=True)
