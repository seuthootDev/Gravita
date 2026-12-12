import numpy as np, sim32, t127a_lay as Y
fuelF = int(round(Y.FUEL*60))
As = np.arange(0, 241, 2); Ns = np.arange(1, fuelF+1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
o = sim32.run(Y.main2(Y.ANSWER), AA, AA+NN, L=0, maxf=1200, trace=True)
w = o['res'] == 1; idx = np.where(w)[0]; print('wins', len(idx))
xs = np.array([t[0][idx] for t in o['tr']]); ys = np.array([t[1][idx] for t in o['tr']]); fr = o['fr'][idx]
GX, GY = np.meshgrid(np.arange(30, 1130, 12), np.arange(30, 620, 12), indexing='ij'); GX = GX.ravel(); GY = GY.ravel()
hit = np.zeros((len(idx), len(GX)), bool)
for t in range(0, len(xs), 1):
    alive = t < fr
    d2 = (xs[t][:, None]-GX[None, :])**2 + (ys[t][:, None]-GY[None, :])**2
    hit |= alive[:, None] & (d2 < 36**2)
cnt = hit.sum(0); frac = cnt/len(idx)
a = AA[idx]; n = NN[idx]
res = []
for c in np.where((frac > 0.1) & (frac < 0.3))[0]:
    if np.hypot(GX[c]-Y.G[0], GY[c]-Y.G[1]) < 90 or np.hypot(GX[c]-Y.PM[0], GY[c]-Y.PM[1]) < 90 or np.hypot(GX[c]-Y.REFL['p'][0], GY[c]-Y.REFL['p'][1]) < 50: continue
    s = hit[:, c]
    res.append((round(frac[c], 2), int(GX[c]), int(GY[c]), 'A', int(a[s].min()), int(a[s].max()), 'N', int(n[s].min()), int(n[s].max()), 'baseA0N38', bool(s[(a == 0) & (n == 38)].any())))
import random; random.seed(1)
res.sort(key=lambda r: (r[4] < 100, r[0]))
for r in res[:40:2]: print(r)
