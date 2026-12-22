import json, numpy as np, t147i_g as g
l = json.load(open('t147i_c.json'))['l']; ls = dict(l, star=(1008., 348.))
W = np.concatenate([np.load(f'_inb_t129_{a}.npz')['W'] for a in (0, 10)])
C = W[(W[:, 0] <= 300) & (W[:, 5] >= .6) & (W[:, 5] <= .9)]; X = C[:, :5].astype(int).T
q = g.go(ls, list(X)); ng = (np.asarray(q['res']) == 1) & ~np.asarray(q['got']); C = C[ng]; print('no-star cands', len(C), 'L', sorted(set(C[:, 0].astype(int).tolist())))
res = []
for v in C:
    b = g.bands(l, v[:5].astype(int).tolist()); res.append((min(b), sum(b), v[:5].astype(int).tolist(), b, round(float(v[5]), 3)))
res.sort(reverse=True)
for x in res[:12]: print(x)
