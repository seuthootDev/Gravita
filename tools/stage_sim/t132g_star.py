# T132g 별 자리 후보: 이긴 입력 표본 궤적이 지나는 비율 0.15~0.35인 칸(물체와 떨어진 곳)
import sys, json, numpy as np, sim33, t132g_s as S
l = json.load(open(sys.argv[1]))[0][1]
LS, AS, NS, res, used = S.lattice(l, 4, 3, 2); idx = np.argwhere(res == 1); r = np.random.default_rng(0)
pick = idx[r.choice(len(idx), min(300, len(idx)), replace=False)]
cell = 20; H = {}
for i, j, k in pick:
    L = int(LS[i]); A = L + int(AS[j]); N = int(NS[k])
    q = sim33.run(l, [A], [A + N], L=L, maxf=L + 1400, trace=True)
    xy = np.array([[t[0][0], t[1][0]] for t in q['tr']]); seen = set()
    for x, y in xy:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                c = (int(x // cell) + dx, int(y // cell) + dy); cx, cy = (c[0] + .5)*cell, (c[1] + .5)*cell
                if (cx - x)**2 + (cy - y)**2 < 30**2: seen.add(c)
    for c in seen: H[c] = H.get(c, 0) + 1
objs = [np.array(t['p']) for t in l['turret']] + [np.array(l['bh'][0]), np.array(l['G'])] + [np.array(w['p']) for w in l['worm']] + [np.array(p) for p in l['rail'][0]['pts']]
out = []
for c, v in H.items():
    f = v / len(pick); P = np.array([(c[0] + .5)*cell, (c[1] + .5)*cell])
    if 0.18 <= f <= 0.32 and S.inside(P, 40) and min(np.hypot(*(P - o)) for o in objs) > 60 and np.hypot(*(P - np.array(l['bh'][0]))) > 70:
        out.append((abs(f - 0.25), f, tuple(P)))
out.sort()
for o in out[:25]: print(round(o[1], 3), o[2])
