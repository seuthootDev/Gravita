import sys, time, numpy as np, sim33, t132a_lay as T
from t132a_g4 import raster, CX, CY
from sim33 import PLANET
SA = np.repeat(np.arange(0, 150, 5), 73); SN = np.tile(np.arange(0, 73), 30)
A1s = [0, 40, 80]; N1s = [3, 6, 9, 12]
rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); res = []
while time.time() - t0 < float(sys.argv[2]):
    cls = int(rng.integers(0, 3)); pp = (float(rng.uniform(1000, 1360)), float(rng.uniform(470, 700)))
    E = (float(rng.uniform(1000, 1400)), float(rng.uniform(450, 730))); ang = np.radians(rng.uniform(0, 360))
    if np.hypot(E[0] - pp[0], E[1] - pp[1]) < PLANET[cls][0] + 60: continue
    M = (E[0] - 80*np.cos(ang), E[1] - 80*np.sin(ang))
    if not (0 < M[0] < 1440 and 0 < M[1] < 756): continue
    T.RAIL = [(1040, 410), (1120, 500), M, E]
    ex = [dict(p=pp, cls=cls)]
    P = []
    for a in A1s:
        b = sim33.run(T.lay(extra=ex), [a]*len(N1s), [a + n for n in N1s], maxf=1000)['board_f']
        for n1, bf in zip(N1s, b):
            if bf >= 0:
                for n2 in range(0, 73): P.append((a, n1, bf + 30, n2))
    if len(P) < 73 * 10: continue
    P = np.array(P)
    r2 = sim33.run(T.lay(extra=ex), P[:, 0], P[:, 0] + P[:, 1], A2=P[:, 2], B2=P[:, 2] + P[:, 3], maxf=1400, trace=True)
    H = raster(r2, 3)
    cand = []
    for ix in range(len(CX)):
        if CX[ix] < 900: continue
        for iy in range(len(CY)):
            if np.hypot(CX[ix] - pp[0], CY[iy] - pp[1]) < PLANET[cls][0] + 50: continue
            w = H[:, ix, iy]
            if w.sum() < 30 or w[P[:, 3] == 0].any() or P[w, 3].max() >= 66: continue
            wid = [int((w & (P[:, 0] == a) & (P[:, 1] == n1)).sum()) for a in A1s for n1 in N1s if ((P[:, 0] == a) & (P[:, 1] == n1)).any()]
            if min(wid) < 7: continue
            cand.append((min(wid), ix, iy))
    if not cand: continue
    rs = sim33.run(T.lay(extra=ex), SA, SA + SN, maxf=1400, trace=True)
    S = raster(rs, 3).sum(0)
    for mw, ix, iy in cand:
        if S[ix, iy] <= 6:
            res.append((int(S[ix, iy]), mw, (pp, cls), [tuple(round(float(v), 1) for v in q) for q in T.RAIL[2:]], float(CX[ix]), float(CY[iy])))
    print('cfg', len(cand), min(S[c[1], c[2]] for c in cand), flush=True)
res.sort(key=lambda t: (t[0], -t[1]))
for r in res[:15]: print(r)
