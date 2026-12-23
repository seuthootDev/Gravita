import json, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; l = dict(l, star=(1036, 252))
V = np.concatenate([g.wins(X, h.Wn(l, X)[0]) for sd in (3, 7, 11, 19, 23) for X in [h.X_(l, m=1000, seed=sd, step=12)]])
print('L hist', np.histogram(V[:, 0], bins=np.arange(0, 3700, 300)))
E = V[V[:, 0] < 1200]; print(len(E))
B = []
for s in E[np.random.default_rng(0).permutation(len(E))[:40]]:
    b = g.bands(l, s.tolist()); B.append((min(b), s.tolist(), b))
B.sort(key=lambda t: -t[0]); print(B[:8])
