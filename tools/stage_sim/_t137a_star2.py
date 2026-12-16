import sys, json, copy, numpy as np, sim34, t137a_s as S
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1])); ST = (4, 4, 2); R = sim34.STAR_R
ax, o = S.lattice(l, ST); W = o['res'] == 1; idx = np.argwhere(W); print('W', len(idx), 'STAR_R', R)
TR = []
for i, j, k in idx:
    L, A, N = int(ax[0][i]), int(ax[1][j]), int(ax[2][k]); q, xy = S.tr(l, L, A, N); TR.append(xy[::2])
objs = [np.array(p['p']) for p in l['planets']] + [np.array(l['G']), np.array(l['bh'][0]), np.array(l['refl'][0]['p'])]
def deep(M):
    D = distance_transform_edt(np.pad(M, ((0, 0), (0, 0), (0, 1))), sampling=ST)[..., :-1]; j = np.unravel_index(np.argmax(D), D.shape)
    return round(float(D[j]), 1), tuple(int(ax[k][j[k]]) for k in range(3))
out = []
for x in range(60, 1400, 15):
    for y in range(40, 720, 15):
        P = np.array([x, y])
        if min(np.hypot(*(P - o_)) for o_ in objs) < 85: continue
        g = np.array([np.hypot(*(t - P).T).min() < R for t in TR])
        f = g.mean()
        if 0.15 <= f <= 0.35:
            G = np.zeros_like(W); G[tuple(idx[g].T)] = True
            db, vb = deep(W & ~G); ds, vs = deep(G)
            out.append((min(db, ds), f, (x, y), db, vb, ds, vs))
out.sort(key=lambda o_: -o_[0])
for o_ in out[:15]: print(o_)
