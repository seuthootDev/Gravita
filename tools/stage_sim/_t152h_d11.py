import json, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; SR = float(F.M.STAR_R)
S1, S0 = [1956, 6, 18, 66, 40], [1956, 5, 18, 60, 40]
z = F.run(l, *[[S1[i], S0[i]] for i in range(5)], maxf=1000, trace=True)
P = [np.array([[t[0][e], t[1][e]] for t in z['tr']])[:z['fr'][e]] for e in range(2)]
V = np.concatenate([g.wins(X, h.Wn(l, X)[0]) for sd in (3, 7, 11, 19) for X in [h.X_(l, m=1000, seed=sd, step=12)]])
zz = F.run(l, *[V[:, i] for i in range(5)], maxf=1000, trace=True); wx = np.array([t[0] for t in zz['tr']]); wy = np.array([t[1] for t in zz['tr']]); f = np.arange(len(wx))[:, None]; wx[f >= zz['fr'][None]] = np.nan
out = []
for x in range(600, 1200, 4):
    for y in range(100, 700, 4):
        d = [float(np.min(np.hypot(*(Q - (x, y)).T))) for Q in P]
        if d[0] > SR - 5 or d[1] < SR + 4: continue
        sw = float((np.nanmin(np.hypot(wx - x, wy - y), 0) < SR).mean())
        if not .55 <= sw <= .85: continue
        out.append((round(sw, 3), round(d[1] - SR, 1), round(SR - d[0], 1), (x, y)))
print(len(out)); out.sort(key=lambda r: (-min(r[1], 10), abs(r[0] - .7)))
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [w_['p'] for w_ in l['worm']] + [l['G']]
k = 0
for r in out:
    p = r[3]
    if min(np.hypot(*(np.array(ob) - p).T)) < 70: continue
    l2 = dict(l, star=p); a = g.bands(l2, S1, got=True); b = g.bands(l2, S0); print(r, a, b, flush=True); k += 1
    if k > 14: break
