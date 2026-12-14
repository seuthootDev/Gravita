import numpy as np, sim33, t132a_lay as T
CS = 12; CX = np.arange(0, 1440, CS) + CS/2; CY = np.arange(0, 756, CS) + CS/2
def raster(r, step=2):
    Tn = len(r['tr']); X = np.array([r['tr'][t][0] for t in range(0, Tn, step)]); Y = np.array([r['tr'][t][1] for t in range(0, Tn, step)])
    n = X.shape[1]; H = np.zeros((n, len(CX), len(CY)), bool); rad = int(np.ceil(44 / CS))
    for e in range(n):
        ix = np.floor(X[:, e] / CS).astype(int); iy = np.floor(Y[:, e] / CS).astype(int)
        for dx in range(-rad, rad + 1):
            for dy in range(-rad, rad + 1):
                jx = ix + dx; jy = iy + dy; m = (jx >= 0) & (jx < len(CX)) & (jy >= 0) & (jy < len(CY))
                jx, jy = jx[m], jy[m]; c = np.hypot(X[m, e] - CX[jx], Y[m, e] - CY[jy]) < 44
                H[e, jx[c], jy[c]] = True
    return H
SA = np.repeat(np.arange(0, 150, 3), 73); SN = np.tile(np.arange(0, 73), 50)
r = sim33.run(T.lay(), SA, SA + SN, maxf=1600, trace=True)
single = raster(r).sum(0)
print('single-reachable cells', (single > 0).sum(), flush=True)
A1s = [0, 30, 60]; N1s = [3, 5, 8, 10, 12]; P = []
for a in A1s:
    b = sim33.run(T.lay(), [a]*len(N1s), [a + n for n in N1s], maxf=1000)['board_f']
    for n1, bf in zip(N1s, b):
        for n2 in range(0, 73): P.append((a, n1, bf + 40, n2))
P = np.array(P)
r2 = sim33.run(T.lay(), P[:, 0], P[:, 0] + P[:, 1], A2=P[:, 2], B2=P[:, 2] + P[:, 3], maxf=1600, trace=True)
H = raster(r2)
out = []
for ix in range(len(CX)):
    for iy in range(len(CY)):
        if np.hypot(CX[ix] - T.ICE[0], CY[iy] - T.ICE[1]) < 95 or np.hypot(CX[ix] - T.FIRE[0], CY[iy] - T.FIRE[1]) < 110: continue
        w = H[:, ix, iy]
        if w[P[:, 3] == 0].any() or w.sum() < 15: continue
        wid = [int((w & (P[:, 0] == a) & (P[:, 1] == n1)).sum()) for a in A1s for n1 in N1s]
        hi = P[w, 3].max()
        if hi >= 70: continue
        if min(wid) >= 6: out.append((int(single[ix, iy]), min(wid), int(np.median(wid)), int(w.sum()), float(CX[ix]), float(CY[iy])))
out.sort(key=lambda t: (t[0], -t[1]))
for o in out[:20]: print(o)
