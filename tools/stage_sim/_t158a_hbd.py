# 블랙홀 B 단계 진단: _t158a_dump*.json(DUMP=1) 배치에서 칸마다 어디서 걸리는지
import json, numpy as np, t158a_g as g
from t158a_g import dist, inb
l = json.load(open('_t158a_dump.json')); d = json.load(open('_t158a_dump2.json')); k0 = d['k0']; E = d['E']; pl = d['pl']; r = np.random.default_rng(1)
X2 = g.pens(r, l, 2, 500, a0=max(0, k0 - 15), a1=k0 + 45); Dp, c = g.density(dict(l, cs=None), 2, X2, f0=k0 + 5); Xn = g.pens(r, l, 2, 400)
Dw, _ = g.density(dict(l, cs=None), 2, Xn, nw=True); st = {}; best = []
q = g.go(dict(l, cs=None), X2, 2); print('X2 res codes', {int(k): int(v) for k, v in zip(*np.unique(q['res'], return_counts=True))}, 'warped', float((q['warped'] > 0).mean()))
for i in range(Dp.shape[0]):
    for j in range(Dp.shape[1]):
        p = (i*c + c/2, j*c + c/2); why = None
        if Dp[i, j] < 2: why = 'dp'
        elif Dw[i, j] > 8: why = 'dw'
        elif dist(p, E) < dist(pl, E) + 30 or dist(p, pl) < 160: why = 'lava'
        elif dist(p, l['ship']) < 260 or not inb(p, 55) or dist(p, l['HA']) < 200 or dist(p, l['WA'][0]) < 180 or dist(p, E) < 120 or min(dist(p, q_['p']) for q_ in l['planets']) < 110: why = 'geo'
        if why: st[why] = st.get(why, 0) + 1; continue
        l2 = dict(l, HB=g.rd(p)); s_ = float((g.go(l2, X2, 2)['res'] == 17).mean()); best.append((round(s_, 3), p, g.idle(l2, 2), round(float((g.go(l2, Xn, 2, nw=True)['res'] == 17).mean()), 3)))
print(st); best.sort(key=lambda x: -x[0]); print(best[:12])
