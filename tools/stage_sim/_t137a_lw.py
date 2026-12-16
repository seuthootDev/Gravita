# T137a 2차: 레이저 reach·aim 훑기 → 출발 창 Lw·깊이(고운 격자)
import sys, json, copy, numpy as np, t137a_g as S
l0 = json.load(open(sys.argv[1]))
for aim in [float(x) for x in sys.argv[2].split(",")]:
    for reach in [float(x) for x in sys.argv[3].split(",")]:
        l = copy.deepcopy(l0); l['turret'][0]['reach'] = float(reach); l['turret'][0]['aim'] = aim
        ax, o = S.lattice(l, (4, 4, 2)); W = o['res'] == 1; G = W & ~W[..., :1] & ~W[..., -1:]
        print(aim, reach, 'W', int(G.sum()), 'Lw', round(float(G.any(axis=(1, 2)).mean()), 3), 'd', round(S.depth(G, (4, 4, 2)), 1), flush=True)
