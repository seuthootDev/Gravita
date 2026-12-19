# T142h 별 자리: 이긴 길에서 28~70px 비킨 점 → 별/WIN 0.15~0.35, 기본 해법은 안 먹는 자리. python t142h_star.py <secs>
import sys, time, math, numpy as np, sim37, t142h_lay as Y
A = np.arange(0, 91, 3); N = np.arange(0, 49, 2); AA, NN = [x.ravel() for x in np.meshgrid(A, N, indexing='ij')]
l = Y.main2(); r = np.random.default_rng(1); pts = []
for L in range(0, 360, 6):
    o = sim37.run(l, L+AA, L+AA+NN, L=L, maxf=L+1200, trace=True); j = np.nonzero(o['res'] == 1)[0]
    if not len(j): continue
    X = np.array([t[0] for t in o['tr']]); Yy = np.array([t[1] for t in o['tr']])
    for q in r.choice(j, min(4, len(j)), replace=False):
        e = int(o['fr'][q]) - L
        for t in range(40, e - 30, 25): pts.append((float(X[t, q]), float(Yy[t, q])))
OBJ = [Y.SHIP, Y.FRB['p'], Y.REFL['p'], Y.G, Y.MAGP['p'], Y.OREF['p'], Y.OH, Y.WBELT['p']]
def far(p): return all(math.dist(p, o) > 95 for o in OBJ) and abs(math.dist(p, Y.HURR['p']) - Y.STORM['R']) > 60 and math.dist(p, Y.HURR['p']) > 110 and 50 < p[0] < 1550 and 50 < p[1] < 706
pts = [(p[0] + d*math.cos(a), p[1] + d*math.sin(a)) for p in pts for d, a in [(r.uniform(28, 70), r.uniform(0, 2*math.pi))]]
pts = [p for p in pts if far(p)]; print('cands', len(pts)); t0 = time.time(); res = []
for p in [pts[i] for i in r.permutation(len(pts))]:
    if time.time() - t0 > float(sys.argv[1]): break
    ls = dict(l, star=p); w = 0; g = 0
    for L in range(0, 360, 8):
        o = sim37.run(ls, L+AA, L+AA+NN, L=L, maxf=L+1200); k = o['res'] == 1; w += k.sum(); g += (k & o['got'].astype(bool)).sum()
    b = sim37.run(ls, [90], [131], L=31, maxf=1500)
    if w and 0.15 <= g/w <= 0.35 and not b['got'][0]: res.append((round(g/w, 3), int(g), (round(p[0], 1), round(p[1], 1)))); print(res[-1], flush=True)
