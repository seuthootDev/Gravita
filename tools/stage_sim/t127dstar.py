# T127d 별 자리: 본 맵 2 WIN 궤적 중 늦게 미는 길(A ≥ 90)만 지나는 칸. 사용: python t127dstar.py
import numpy as np, sim32, t127d_lay as Y
lay = Y.main2(Y.ANSWER); F = int(round(Y.FUEL*60))
Ls = np.arange(0, 300, 10); As = np.arange(0, 151, 3); Ns = np.arange(1, F+1)
LL, AA, NN = [g.ravel() for g in np.meshgrid(Ls, As, Ns, indexing='ij')]
o = sim32.run(lay, AA, AA+NN, L=0, maxf=1500, shift=LL)
w = np.where(o['res'] == 1)[0]; print('WIN', len(w))
o = sim32.run(lay, AA[w], AA[w]+NN[w], L=0, maxf=1500, shift=LL[w], trace=True)
tr = o['tr']; xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr]); lim = np.minimum(o['fr'], len(tr))
XS = np.arange(300, 1100, 12); YS = np.arange(60, 600, 12)
CX, CY = [g.ravel() for g in np.meshgrid(XS, YS, indexing='ij')]
hit = np.zeros((len(w), len(CX)), bool)
for i in range(len(w)):
    x = xs[:lim[i]:2, i]; y = ys[:lim[i]:2, i]
    hit[i] = ((x[:, None]-CX)**2 + (y[:, None]-CY)**2 < 28**2).any(0)
late = AA[w] >= 90
good = np.hypot(CX-Y.G[0], CY-Y.G[1]) > 70
for q in (Y.MGR['p'], Y.MAGO['p']): good &= np.hypot(CX-q[0], CY-q[1]) > 80
nl = hit[late].sum(0); ne = hit[~late].sum(0); frac = hit.mean(0)
print('late total', late.sum())
sc = np.where(good & (frac >= 0.08) & (frac <= 0.45), nl - 3*ne, -10**6)
Nw = NN[w]; Aw = AA[w]
from itertools import product
res = []
for c in np.where(good & (frac >= 0.15) & (frac <= 0.35))[0]:
    h = hit[:, c]
    # 별 = 길이 한쪽 끝(긴 쪽 또는 짧은 쪽)으로 갈리는지: 같은 (L,A)에서 N 순서 분리 정도
    sep = abs(Nw[h].mean() - Nw[~h].mean()) / (Nw.std() + 1e-9)
    res.append((sep, CX[c], CY[c], frac[c], Nw[h].mean(), Nw[~h].mean(), Aw[h].mean()))
res.sort(reverse=True)
for r in res[:10]: print('sep %.2f (%d,%d) frac %.2f Nstar %.1f Nother %.1f Astar %.0f' % r)
