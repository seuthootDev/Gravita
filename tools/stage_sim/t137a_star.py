# T137a 별 자리: 이긴 입력 표본 궤적이 지나는 비율 0.18~0.32 칸 → 별 놓고 기본(별 없음)·별 해법 깊이. python t137a_star.py <lay.json> [x,y]
import sys, json, copy, numpy as np, sim34, t137a_s as S
from scipy.ndimage import distance_transform_edt
l = json.load(open(sys.argv[1])); ST = (4, 4, 2)
ax, o = S.lattice(l, ST); W = o['res'] == 1
def deep(M):
    D = distance_transform_edt(np.pad(M, ((0, 0), (0, 0), (0, 1))), sampling=ST)[..., :-1]; j = np.unravel_index(np.argmax(D), D.shape)
    return round(float(D[j]), 1), tuple(int(ax[k][j[k]]) for k in range(3))
if len(sys.argv) > 2:
    cands = [tuple(map(float, sys.argv[2].split(',')))]
else:
    idx = np.argwhere(W); r = np.random.default_rng(0); pick = idx[r.choice(len(idx), min(300, len(idx)), replace=False)]; cell = 20; H = {}
    objs = [np.array(p['p']) for p in l['planets']] + [np.array(l['G']), np.array(l['bh'][0]), np.array(l['refl'][0]['p'])]
    for i, j, k in pick:
        L, A, N = int(ax[0][i]), int(ax[1][j]), int(ax[2][k]); q, xy = S.tr(l, L, A, N); seen = set()
        for x, y in xy: seen.add((int(x // cell), int(y // cell)))
        for c in seen: H[c] = H.get(c, 0) + 1
    out = []
    for c, v in H.items():
        f = v/len(pick); P = np.array([(c[0] + .5)*cell, (c[1] + .5)*cell])
        if 0.15 <= f <= 0.35 and S.inside(P, 40) and min(np.hypot(*(P - o_)) for o_ in objs) > 90: out.append((abs(f - 0.25), f, tuple(P)))
    out.sort(); cands = [o_[2] for o_ in out[:12]]
for c in cands:
    q = copy.deepcopy(l); q['star'] = c; o2 = S.lattice(q, ST)[1]; got = (o2['res'] == 1) & o2['got']
    if not got.any(): continue
    db, vb = deep(W & ~got); ds, vs = deep(got)
    print('star', c, 'star/WIN', round(float(got.sum()/W.sum()), 3), 'base depth', db, vb, 'star depth', ds, vs, flush=True)
