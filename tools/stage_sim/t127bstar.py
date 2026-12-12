import numpy as np, sim32, t127b_lay as Y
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
a = AA[idx]; n = NN[idx]
res = []
basez = (n >= 25)
for c in range(len(GX)):
    s_ = hit[:, c]
    if s_.sum() < 20 or (s_ & basez).any(): continue
    if np.hypot(GX[c]-Y.G[0], GY[c]-Y.G[1]) < 80 or np.hypot(GX[c]-Y.PMO[0], GY[c]-Y.PMO[1]) < 80 or np.hypot(GX[c]-Y.BH[0], GY[c]-Y.BH[1]) < 80: continue
    wid = []
    for av in np.unique(a[s_]):
        ns = n[s_ & (a == av)]; wid.append(ns.max()-ns.min()+1)
    res.append((float(np.median(wid)), round(s_.mean(), 2), int(GX[c]), int(GY[c]), 'A', int(a[s_].min()), int(a[s_].max()), 'N', int(n[s_].min()), int(n[s_].max())))
res.sort(key=lambda r: (-r[0], -r[1]))
for r in res[:25]: print(r)
