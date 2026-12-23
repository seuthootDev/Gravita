import json, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; SR = float(F.M.STAR_R); p = (1104, 202)
S1, S0 = [1956, 6, 18, 66, 40], [1956, 5, 18, 60, 40]; l2 = dict(l, star=p)
one = lambda l_, s: (int(F.run(l_, *[[x] for x in s], maxf=1000)['res'][0]), bool(F.run(l_, *[[x] for x in s], maxf=1000)['got'][0]))
for nm, s in (('base', S0), ('star', S1)):
    print(nm, one(l2, s), 'notanker', one(g.rm(l2, ('turret', 0)), s), 'nopush1', one(l2, [s[0], s[1], 0, s[2] + s[3], s[4]]), 'nopush2', one(l2, s[:4] + [0]), 'nowm', one(h.nowm(l2), s))
X = h.X_(l, m=1000, seed=3, step=12); V = g.wins(X, h.Wn(l, X)[0]); q = F.run(l2, *[V[:, i] for i in range(5)], maxf=1000); print('sw', len(V), float(q['got'][q['res'] == 1].mean()))
X = h.X_(l, m=1000, seed=7, step=12); V = g.wins(X, h.Wn(l, X)[0]); q = F.run(l2, *[V[:, i] for i in range(5)], maxf=1000); print('sw2', len(V), float(q['got'][q['res'] == 1].mean()))
print('idle', g.idle(l2, 6))
