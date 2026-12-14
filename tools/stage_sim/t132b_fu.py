import sys, numpy as np, sim33, t132b_lay as T
dy = 250
C = {'ship': (100.0, 200+dy), 'v0': (150.0, 0.0), 'geo': {'p': (501.8, 254.7+dy), 'r': 80.2, 'flip': 1.09, 'phase': 0.0}, 'bh': (766.4, 389.4+dy), 'big': {'p': (1025.1, 173.8+dy), 'cls': 2}}
T.SHIP = C['ship']; T.V0 = C['v0']
G = tuple(float(v) for v in sys.argv[1].split(','))
for fu in [float(x) for x in sys.argv[2].split(',')]:
    T.FUEL = fu; l = T.lay(geo=C['geo'], bh=C['bh'], big=C['big'], G=G)
    Ls = range(0, 130, 4); N1s = range(0, 25, 2); D2s = range(60, 261, 20); N2s = range(0, 76, 2)
    P = np.array([(L, n1, d2, n2) for L in Ls for n1 in N1s for d2 in D2s for n2 in N2s]); res = np.zeros(len(P), int); used = np.zeros(len(P))
    for L in Ls:
        m = P[:, 0] == L; q = P[m]
        r = sim33.run(l, np.full(len(q), L+10), L+10+q[:, 1], A2=L+q[:, 2], B2=L+q[:, 2]+q[:, 3], L=L, maxf=1100)
        res[m] = r['res']; used[m] = r['used']
    W = res == 1; empty = used > 0.995
    okL = len(set(P[W & ~empty, 0]))
    # 묶음별 위 경계 있음?
    g = {}
    for i in np.where(W)[0]: g.setdefault(tuple(P[i, :3]), []).append(empty[i])
    nb = sum(1 for v in g.values() if not any(v))
    print(fu, 'WIN', W.sum(), 'empty-wins', (W & empty).sum(), 'groups', len(g), 'bounded groups', nb, 'okL', okL, 'used med', np.round(np.median(used[W & ~empty]), 2) if (W & ~empty).any() else None, flush=True)
