# T132i 별 자리 후보: 이긴 입력 표본 궤적이 지나는 비율 0.18~0.32인 칸(물체와 떨어진 곳). python t132i_star.py <lay.json>
import sys, json, numpy as np, t132i_s as S
l = json.load(open(sys.argv[1])); ax, res, used, br = S.lattice(l, (4, 3, 8, 2)); idx = np.argwhere(res == 1); r = np.random.default_rng(0)
pick = idx[r.choice(len(idx), min(400, len(idx)), replace=False)]; cell = 20; H = {}; B = {}
for i, j, k, m in pick:
    L, N1, A2, N2 = (int(ax[0][i]), int(ax[1][j]), int(ax[2][k]), int(ax[3][m])); q, xy = S.trace(l, L, N1, A2, N2); seen = set()
    for x, y in xy:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                c = (int(x // cell) + dx, int(y // cell) + dy); cx, cy = (c[0] + .5)*cell, (c[1] + .5)*cell
                if (cx - x)**2 + (cy - y)**2 < 34**2: seen.add(c)
    b = 'U' if br[i, j, k, m] & 1 else 'D'
    for c in seen: H[c] = H.get(c, 0) + 1; B.setdefault(c, set()).add(b)
objs = [np.array(p['p']) for p in l['planets']] + [np.array(l['G']), np.array(l['turret'][0]['p']), np.array(l['geo'][0]['p'])]
out = []
for c, v in H.items():
    f = v / len(pick); P = np.array([(c[0] + .5)*cell, (c[1] + .5)*cell])
    if 0.18 <= f <= 0.32 and S.inside(P, 40) and min(np.hypot(*(P - o)) for o in objs) > 90:
        out.append((abs(f - 0.25), f, tuple(P), ''.join(sorted(B[c]))))
out.sort()
for o in out[:30]: print(round(o[1], 3), o[2], o[3])
