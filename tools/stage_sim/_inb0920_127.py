# INBOX 2026-12-22 09:20: Stage 127 아이템 해법(거대 플레어 마그네타 능력 무효 = 이제 능력 꺼짐) 다시 찾기. 배치 그대로.
import numpy as np, t147g_g as g, t147g_lay as LY, sys
l = LY.base(); lj = g.off(l, 'planets', 1); lj['planets'][1]['strong'] = False  # sim42.off_full과 같음
print('base SOL with item', g.go(lj, LY.SOL)[0]['res'], flush=True)
X = g.samples(l, LY.SOL, int(sys.argv[1]) if len(sys.argv) > 1 else 72000, 3, 15)
w0 = g.res(l, X, maxf=1200) == 1; w1 = g.res(lj, X, maxf=1200) == 1
closed = w1.any(1) & ~w0.any(1)
print('L win frac base', w0.any(1).mean(), 'item', w1.any(1).mean(), 'item-only L', X[0][closed].tolist(), flush=True)
w1o = w1 & ~w0  # 아이템 없으면 지는 표본
V = g.wins(X, w1o); print('item-only wins', len(V), flush=True)
if len(V):
    for b in g.pick(lj, V, 30, 400)[:3]:
        q = g.go(l, b[2])[0]; qi = g.go(lj, b[2])[0]
        print('ITEM', b[1], b[2], 'abs', g.absS(lj, b[2]), 'used', qi['used'].round(3), 'fr', qi['fr'], 'without', q['res'], flush=True)
