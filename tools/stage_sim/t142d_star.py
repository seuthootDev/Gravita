# T142d 별 자리: 이긴 길 위 점 후보 → 별/WIN 0.15~0.35, 물체와 떨어진 자리. python t142d_star.py <secs>
import sys, time, math, numpy as np, sim36, t142d_lay as Y
A = np.arange(0, 91, 3); N = np.arange(0, 37, 2); AA, NN = [x.ravel() for x in np.meshgrid(A, N, indexing='ij')]
l = Y.main2(); r = np.random.default_rng(1); pts = []
for L in range(0, 720, 12):
    o = sim36.run(l, L+AA, L+AA+NN, L=L, maxf=L+1100, trace=True); j = np.nonzero(o['res'] == 1)[0]
    if not len(j): continue
    X = np.array([t[0] for t in o['tr']]); Yy = np.array([t[1] for t in o['tr']])
    for q in r.choice(j, min(4, len(j)), replace=False):
        e = int(o['fr'][q]) - L
        for t in range(40, e - 30, 25): pts.append((float(X[t, q]), float(Yy[t, q])))
OBJ = [Y.SHIP, Y.LN2['p'], Y.SMBH['p'], Y.G, Y.MAGP['p'], Y.OH] + [j['p'] for j in Y.JETS] + [Y.WBELT['p'], Y.WORM[0], Y.WORM[1]]
def far(p): return all(math.dist(p, o) > 95 for o in OBJ) and abs(math.dist(p, Y.SMBH['p']) - 180) > 30 and 50 < p[0] < 1390 and 50 < p[1] < 706
pts = [(p[0] + d*math.cos(a), p[1] + d*math.sin(a)) for p in pts for d, a in [(r.uniform(28, 70), r.uniform(0, 2*math.pi))]]
pts = [p for p in pts if far(p)]; print('cands', len(pts)); t0 = time.time(); res = []
for p in [pts[i] for i in r.permutation(len(pts))]:
    if time.time() - t0 > float(sys.argv[1]): break
    ls = dict(l, star=p); w = 0; g = 0
    for L in range(0, 720, 16):
        o = sim36.run(ls, L+AA, L+AA+NN, L=L, maxf=L+1100); k = o['res'] == 1; w += k.sum(); g += (k & o['got'].astype(bool)).sum()
    if w: res.append((round(g/w, 3), int(g), (round(p[0], 1), round(p[1], 1)))); print(res[-1], flush=True)
