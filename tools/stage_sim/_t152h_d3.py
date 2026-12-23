import json, math, numpy as np, t152h_g as h, t152c_g as g, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; SOL = [1956, 12, 17, 50, 40]; SR = float(F.M.STAR_R)
zb = F.run(l, *[[v] for v in SOL], maxf=1000, trace=True); B = np.array([[t[0][0], t[1][0]] for t in zb['tr']])[:int(zb['fr'][0])]
X = h.X_(l, m=1000, seed=3, step=12); V = g.wins(X, h.Wn(l, X)[0])
zz = F.run(l, *[V[:, i] for i in range(5)], maxf=1000, trace=True)
wx = np.array([t[0] for t in zz['tr']]); wy = np.array([t[1] for t in zz['tr']]); f = np.arange(len(wx))[:, None]; wx[f >= zz['fr'][None]] = np.nan
print('SR', SR, 'len', len(B))
for k in range(0, len(B), 12):
    row = []
    for off in (-40, -24, -12, 0, 12, 24, 40):
        t = B[min(k+2, len(B)-1)] - B[max(k-2, 0)]; n = np.array([-t[1], t[0]]) / (np.hypot(*t) + 1e-9); p = B[k] + n*off
        row.append(round(float((np.nanmin(np.hypot(wx - p[0], wy - p[1]), 0) < SR).mean()), 2))
    print(k, B[k].round(0).tolist(), row)
