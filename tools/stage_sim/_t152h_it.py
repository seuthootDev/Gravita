import json, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; l = dict(l, star=(1036, 252)); li = g.off(l, ('planets', 1), 'gravity_down')
VI = []; 
for sd in (3, 7, 11):
    X = h.X_(l, m=1000, seed=sd, step=12); wi = h.Wn(li, X)[0]; w0 = h.Wn(l, X)[0]; print('item', wi.sum(), 'plain', w0.sum(), flush=True); VI.append(g.wins(X, wi & ~w0))
C = np.concatenate(VI); print('item-only', len(C), 'L range', np.percentile(C[:, 0], [0, 50, 100]) if len(C) else None)
best = []
for c in C[np.random.default_rng(1).permutation(len(C))[:80]]:
    s = c.tolist(); b = g.bands(li, s); best.append((min(b), s, b))
best.sort(key=lambda t: -t[0]); print(best[:6])
