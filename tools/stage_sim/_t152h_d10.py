import json, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]
pts = [(1152, 162), (1128, 182), (1104, 202), (1080, 222), (1052, 246), (1040, 250), (1056, 238), (1016, 270), (1136, 166), (1144, 158)]
VS = []
for sd in (3, 7, 11, 19):
    X = h.X_(l, m=1000, seed=sd, step=12); VS.append(g.wins(X, h.Wn(l, X)[0]))
V = np.concatenate(VS); print('wins', [len(v) for v in VS])
for p in pts:
    l2 = dict(l, star=p); q = F.run(l2, *[V[:, i] for i in range(5)], maxf=1000); gw = q['got'][q['res'] == 1]
    per = []; i0 = 0
    for v in VS: per.append(round(float(gw[i0:i0 + len(v)].mean()), 2)); i0 += len(v)
    print(p, round(float(gw.mean()), 3), per)
