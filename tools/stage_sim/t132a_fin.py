# 구간 [3]: 길 출구 뒤 둘째 밀기 N2. 행성 하나 무작위 + Goal 칸.
import sys, time, numpy as np, sim33, t132a_lay as T
from sim33 import PLANET
N1s = [4, 6, 8, 10, 12]; A1 = 30
D2 = np.arange(0, 60, 6); N2 = np.arange(0, 60, 3)
plans = [(n1, d, n2) for n1 in N1s for d in D2 for n2 in N2]
base = sim33.run(T.lay(), [A1]*len(N1s), [A1 + n for n in N1s], maxf=1000)
EX = dict(zip(N1s, base['exit_f'])); print('exit', EX, flush=True)
PA = np.array([A1 for p in plans]); PB = np.array([A1 + p[0] for p in plans])
PA2 = np.array([EX[p[0]] + p[1] for p in plans]); PB2 = PA2 + np.array([p[2] for p in plans])
PN1 = np.array([p[0] for p in plans]); PN2 = np.array([p[2] for p in plans])
CX = np.arange(40, 1000, 24) + 12; CY = np.arange(24, 740, 24) + 12
def cover(l):
    r = sim33.run(l, PA, PB, A2=PA2, B2=PB2, maxf=1500, trace=True)
    Tn = len(r["tr"])
    if Tn <= 562: return r, np.zeros((len(plans), len(CX), len(CY)), bool)
    X = np.array([r['tr'][t][0] for t in range(560, Tn, 2)]); Y = np.array([r['tr'][t][1] for t in range(560, Tn, 2)])
    hit = np.zeros((len(plans), len(CX), len(CY)), bool)
    for e in range(len(plans)):
        d = np.hypot(X[:, e, None, None] - CX[None, :, None], Y[:, e, None, None] - CY[None, None, :])
        hit[e] = (d < 44).any(0)
    return r, hit
rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); best = []
while time.time() - t0 < float(sys.argv[2]):
    E = (float(rng.uniform(820, 1010)), float(rng.uniform(560, 730))); ang = np.radians(rng.uniform(140, 220))
    M = (E[0] - 90*np.cos(ang), E[1] - 90*np.sin(ang))
    rail = [(1040, 410), (1120, 500), (1110, 600), M, E]
    if E[0] > 1000 and E[1] < 620: continue
    T.RAIL = rail
    r, h = cover(T.lay())
    if r['board_f'].max() < 0: continue
    li = T.lay(); li['planets'][1]['item'] = 'gravity_off'; r0, h0 = cover(li)
    for ix in range(len(CX)):
        for iy in range(len(CY)):
            if np.hypot(CX[ix] - T.ICE[0], CY[iy] - T.ICE[1]) < 90 or np.hypot(CX[ix] - T.FIRE[0], CY[iy] - T.FIRE[1]) < 100: continue
            w = h[:, ix, iy]
            if w.sum() < 15 or w[PN2 == 0].any() or h0[:, ix, iy].sum() > 0.2 * w.sum(): continue
            if (PN2[w] >= 54).any(): continue
            okn1 = len(set(PN1[w]))
            if okn1 < 4: continue
            best.append((int(w.sum()), okn1, int(PN2[w].min()), int(PN2[w].max()), int(h0[:, ix, iy].sum()), [tuple(round(float(v), 1) for v in q) for q in rail[3:]], int(CX[ix]), int(CY[iy])))
best.sort(key=lambda t: -t[0])
for b in best[:15]: print(b)
