import sys, numpy as np, sim33, t132b_lay as T
dy = 250
C = {'ship': (100.0, 200+dy), 'v0': (150.0, 0.0), 'geo': {'p': (501.8, 254.7+dy), 'r': 80.2, 'flip': 1.09, 'phase': 0.0}, 'bh': (766.4, 389.4+dy), 'big': {'p': (1025.1, 173.8+dy), 'cls': 2}}
T.SHIP = C['ship']; T.V0 = C['v0']
G = tuple(float(v) for v in sys.argv[1].split(','))
l = T.lay(geo=C['geo'], bh=C['bh'], big=C['big'], G=G)
PER = 130; CS = 10; NX, NY = 144, 76
Ls = range(0, PER, 4); N1s = range(0, 25, 2); D2s = range(60, 261, 20); N2s = range(0, 76, 2)
P = np.array([(L, n1, d2, n2) for L in Ls for n1 in N1s for d2 in D2s for n2 in N2s])
Hh = np.zeros((NY, NX), int); Hw = np.zeros((NY, NX), int); res = np.zeros(len(P), int)
for L in Ls:
    m = np.where(P[:, 0] == L)[0]; q = P[m]
    r = sim33.run(l, np.full(len(q), L+10), L+10+q[:, 1], A2=L+q[:, 2], B2=L+q[:, 2]+q[:, 3], L=L, maxf=1100, trace=True)
    res[m] = r['res']
    X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']])
    for j, i in enumerate(m):
        if r['res'][j] != 1: continue
        hold = q[j, 1] + q[j, 3] >= 70
        k = r['fr'][j] - L; cx = np.clip((X[:k, j] // CS).astype(int), 0, NX-1); cy = np.clip((Y[:k, j] // CS).astype(int), 0, NY-1)
        M = np.zeros((NY, NX), bool)
        for ddx in (-2, -1, 0, 1, 2):
            for ddy in (-2, -1, 0, 1, 2): M[np.clip(cy+ddy, 0, NY-1), np.clip(cx+ddx, 0, NX-1)] = True
        if hold: Hh += M
        else: Hw += M
W = res == 1; hold = (P[:, 1] + P[:, 3] >= 70)
print('wins', W.sum(), 'hold wins', (W & hold).sum(), 'band wins', (W & ~hold).sum())
c = [(Hh[y, x], Hw[y, x], x*CS+5, y*CS+5) for y in range(NY) for x in range(NX) if Hh[y, x] > 0 and Hw[y, x] <= 0.02*(W & ~hold).sum()]
c.sort(key=lambda t: -t[0])
for t in c[:15]: print(t)
np.savez('_t132b_ast.npz', Hh=Hh, Hw=Hw)
