# T137a 2차: v0 훑기 → 출발 창 Lw·깊이(고운 격자)
import sys, json, copy, numpy as np, t137a_g as S
l0 = json.load(open(sys.argv[1]))
for v in np.arange(float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])):
    l = copy.deepcopy(l0); l['v0'] = (float(v), 0.0)
    ax, o = S.lattice(l, (4, 4, 2)); W = o['res'] == 1; G = W & ~W[..., :1] & ~W[..., -1:]
    print(round(v, 1), 'W', int(G.sum()), 'Lw', round(float(G.any(axis=(1, 2)).mean()), 3), 'd', round(S.depth(G, (4, 4, 2)), 1), flush=True)
