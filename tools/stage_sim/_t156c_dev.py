import json, os, numpy as np, t156c_g as G, t152c_g as g
o, l, S = json.load(open('t156c_c.json'))[0]; SOL = [200, 20, 33, 178, 7]
X = G.X_(l, m=3000); w, _ = G.Wn(l, X); V = g.wins(X, w); V = V[np.random.default_rng(2).permutation(len(V))]
q, TB = G.xy(l, SOL); TB = TB[:int(q['fr'][0])]; RB = []
for v in V:
    b = g.bands(l, v.tolist())
    if min(b) >= 6:
        qv, T = G.xy(l, v.tolist()); T = T[:int(qv['fr'][0])]; d = np.array([np.hypot(TB[:, 0]-p[0], TB[:, 1]-p[1]).min() for p in T[:, :2]])
        k = int(np.argmax(d)); print(v.tolist(), b, 'maxdev', round(d.max()), 'at', T[k, :2].round(), 'k', k, flush=True)
