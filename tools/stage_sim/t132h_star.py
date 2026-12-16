# T132h 별 자리: 본 맵 2 WIN 궤적이 지나는 칸 중 frac 0.15~0.35, N(길이)으로 갈리는 칸. 사용: python t132h_star.py
import numpy as np, sim33, t132h_lay as Y
lay = Y.main2(Y.ANSWER); F = int(round(Y.FUEL*60)); As = np.arange(0, 130, 6); Ns = np.arange(1, F+1)
AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
XS = np.arange(250, 1300, 12); YS = np.arange(40, 720, 12); CX, CY = [g.ravel() for g in np.meshgrid(XS, YS, indexing='ij')]
H = []; NW = []; AW = []
for L in list(range(0, 90, 10)) + list(range(140, 190, 10)) + [290]:
    o = sim33.run(lay, L+AA, L+AA+NN, L=L, maxf=L+1300); w = np.where(o['res'] == 1)[0]
    if not len(w): continue
    o = sim33.run(lay, L+AA[w], L+AA[w]+NN[w], L=L, maxf=L+1300, trace=True)
    tr = o['tr']; xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr]); lim = np.minimum(o['fr']-L, len(tr))
    for i in range(len(w)):
        x = xs[:lim[i]:2, i]; y = ys[:lim[i]:2, i]
        H.append(((x[:, None]-CX)**2 + (y[:, None]-CY)**2 < 28**2).any(0))
    NW += list(NN[w]); AW += list(AA[w])
H = np.array(H); NW = np.array(NW); AW = np.array(AW); frac = H.mean(0); print('WIN runs', len(H))
good = np.hypot(CX-Y.G[0], CY-Y.G[1]) > 70
for q in (Y.MGR['p'], Y.MAGO['p'], Y.PL['p'], Y.PULSAR['p']): good &= np.hypot(CX-q[0], CY-q[1]) > 80
res = []
for c in np.where(good & (frac >= 0.15) & (frac <= 0.35))[0]:
    h = H[:, c]; sep = abs(NW[h].mean() - NW[~h].mean()) / (NW.std() + 1e-9)
    res.append((round(float(sep), 2), int(CX[c]), int(CY[c]), round(float(frac[c]), 2), round(float(NW[h].mean()), 1), round(float(NW[~h].mean()), 1), round(float(AW[h].mean()))))
res.sort(reverse=True)
for r in res[:15]: print(r)
