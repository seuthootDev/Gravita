# T137e 별 자리(t137c_star 틀): 이긴 궤적이 지나는 6px 칸(별 반지름만큼 넓힘) → 비율 0.15~0.35 칸 + 기본/별 깊이(격자 3,3,2)
import sys, json, numpy as np, sim34, t137e_g as S
from scipy.ndimage import distance_transform_edt, binary_dilation
l = json.load(open(sys.argv[1])); ST = (3, 3, 2); R = sim34.STAR_R - 3; C = 6
ax, o = S.lattice(l, ST, A=(80, 150)); W = o['res'] == 1; idx = np.argwhere(W); print('W', len(idx), 'R', R)
nx, ny = 1728 // C, 756 // C; V = np.zeros((len(idx), nx, ny), bool); k_ = int(np.ceil(R / C))
yy, xx = np.mgrid[-k_:k_ + 1, -k_:k_ + 1]; st = np.hypot(xx, yy)*C <= R; G0 = np.array(l['fin']['p'])
for n, (i, j, k) in enumerate(idx):
    q, xy = S.tr(l, int(ax[0][i]), int(ax[1][j]), int(ax[2][k])); kk = int(np.argmax(np.hypot(*(xy - G0).T) < 60)); xy = xy[:kk]  # 퍼즐 구간만(피날레 앞)
    c = (xy // C).astype(int); c = c[(c[:, 0] >= 0) & (c[:, 0] < nx) & (c[:, 1] >= 0) & (c[:, 1] < ny)]
    m = np.zeros((nx, ny), bool); m[c[:, 0], c[:, 1]] = True; V[n] = binary_dilation(m, st)
f = V.mean(0); objs = [np.array(p['p']) for p in l['planets']] + [np.array(r_['p']) for r_ in l['refl']] + [np.array(s_['p']) for s_ in l['sun']] + [G0]
def deep(M):
    D = distance_transform_edt(np.pad(M, ((0, 0), (0, 0), (0, 1))), sampling=ST)[..., :-1]; j = np.unravel_index(np.argmax(D), D.shape)
    return round(float(D[j]), 1), tuple(int(ax[k][j[k]]) for k in range(3))
out = []
for cx, cy in np.argwhere((f >= 0.15) & (f <= 0.35))[::3]:
    P = np.array([(cx + .5)*C, (cy + .5)*C])
    if min(np.hypot(*(P - o_)) for o_ in objs) < 85 or not S.inside(P, 40): continue
    G = np.zeros_like(W); G[tuple(idx[V[:, cx, cy]].T)] = True; db, vb = deep(W & ~G); ds, vs = deep(G)
    out.append((min(db, ds), round(float(f[cx, cy]), 2), tuple(P), db, vb, ds, vs))
out.sort(key=lambda o_: -o_[0])
for o_ in out[:12]: print(o_)
