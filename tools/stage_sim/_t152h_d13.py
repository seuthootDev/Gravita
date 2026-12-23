import json, sys, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; SR = float(F.M.STAR_R)
S1, S0 = [1956, 6, 18, 66, 40], [1956, 13, 18, 52, 40]
z = F.run(l, *[[S1[i], S0[i]] for i in range(5)], maxf=1000, trace=True)
P = [np.array([[t[0][e], t[1][e]] for t in z['tr']])[:z['fr'][e]] for e in range(2)]
VS = [g.wins(X, h.Wn(l, X)[0]) for sd in (3, 7, 11, 19, 23) for X in [h.X_(l, m=1000, seed=sd, step=12)]]; V = np.concatenate(VS)
one = lambda l_, s: tuple(int(x) for x in (lambda q: (q['res'][0], q['got'][0]))(F.run(l_, *[[x] for x in s], maxf=1000)))
for p in [(1032, 254), (1040, 246), (1048, 238), (1036, 252), (1044, 242), (1056, 230)]:
    l2 = dict(l, star=p); d = [float(np.min(np.hypot(*(Q - p).T))) for Q in P]
    q = F.run(l2, *[V[:, i] for i in range(5)], maxf=1000); gw = q['got'][q['res'] == 1]; per = []; i0 = 0
    for v in VS: per.append(round(float(gw[i0:i0 + len(v)].mean()), 2)); i0 += len(v)
    print(p, 'margins star', round(SR - d[0], 1), 'base', round(d[1] - SR, 1), 'sw', round(float(gw.mean()), 3), per, 'sb', g.bands(l2, S1, got=True), 'bb', g.bands(l2, S0), flush=True)
l2 = dict(l, star=(1040, 246))
for nm, s in (('base', S0), ('star', S1)):
    print(nm, one(l2, s), 'notanker', one(g.rm(l2, ('turret', 0)), s), 'nopush1', one(l2, [s[0], s[1], 0, s[2] + s[3], s[4]]), 'nopush2', one(l2, s[:4] + [0]), 'nowm', one(h.nowm(l2), s))
