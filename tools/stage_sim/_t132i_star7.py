# 밀기 하나 별 자리: python _t132i_star7.py <lay.json>
import sys, json, numpy as np, t132i_s as S, t132i_s3 as S3
l = json.load(open(sys.argv[1])); ax, res, used, br, _ = S3.lattice(l, (4, 4, 2), A=(40, 640)); W = res == 1; G = W & ~W[..., -1:] & ~W[..., :1]
idx = np.argwhere(G); r = np.random.default_rng(0); pick = idx[r.choice(len(idx), min(400, len(idx)), replace=False)]; cell = 20; H = {}
for i, j, k in pick:
    q, xy = S3.tr(l, int(ax[0][i]), int(ax[1][j]), int(ax[2][k])); seen = set()
    for x, y in xy:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                c = (int(x // cell) + dx, int(y // cell) + dy); cx, cy = (c[0] + .5)*cell, (c[1] + .5)*cell
                if (cx - x)**2 + (cy - y)**2 < 34**2: seen.add(c)
    for c in seen: H[c] = H.get(c, 0) + 1
objs = [np.array(p['p']) for p in l['planets']] + [np.array(l['G']), np.array(l['geo'][0]['p'])]
out = []
for c, v in H.items():
    f = v/len(pick); P = np.array([(c[0] + .5)*cell, (c[1] + .5)*cell])
    if 0.15 <= f <= 0.35 and 50 < P[0] < 1550 and 50 < P[1] < 706 and min(np.hypot(*(P - o)) for o in objs) > 90: out.append((abs(f - .25), round(f, 3), tuple(P)))
out.sort(); [print(o[1], o[2]) for o in out[:25]]
