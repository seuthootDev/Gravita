# T128e 본 맵 2 해법 표(L 하나) + 별 자리(WIN 런 중 15~45%가 지나는 칸, Goal·천체에서 떨어짐).
import sys, numpy as np, sim33, t128e_lay as Y
L = int(sys.argv[1]); F = int(round(Y.FUEL*60))
As = np.arange(0, 151, 3); Ns = np.arange(1, F+1)
AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
lay = Y.main2(0)
o = sim33.run(lay, L+AA, L+AA+NN, L=L, maxf=L+1500, trace=True); w = o['res'] == 1
t = w.reshape(len(As), len(Ns))
for i in range(0, len(As), 3):
    if t[i].any(): print('A', As[i], 'N', Ns[t[i]].min(), '-', Ns[t[i]].max(), t[i].sum())
print('WIN', w.sum(), 'fr', o['fr'][w].min(), o['fr'][w].max())
tr = o['tr']; xs = np.array([q[0] for q in tr]); ys = np.array([q[1] for q in tr]); T = len(tr)
idx = np.where(w)[0]; C = 24; GX, GY = 80, 32
m = np.zeros((len(idx), GX, GY), bool)
for k, e in enumerate(idx):
    n = min(int(o['fr'][e]) - L, T); x = xs[:n, e]; y = ys[:n, e]; s = (x >= 0) & (x < 1920) & (y >= 0) & (y < 756)
    m[k, (x[s]//C).astype(int), (y[s]//C).astype(int)] = True
fr = m.mean(0); best = []
for i in range(GX):
    for j in range(GY):
        x, y = (i+.5)*C, (j+.5)*C
        if 0.15 <= fr[i, j] <= 0.45 and min(np.hypot(x-q[0], y-q[1]) for q in (Y.G, Y.E, Y.OPL['p'], Y.BHP, Y.FIN['bh'][0], Y.FIN['planets'][0]['p'], Y.SHIP)) > 110:
            best.append((fr[i, j], x, y))
best.sort(key=lambda b: abs(b[0]-0.3))
print('star cells', [(round(f, 2), x, y) for f, x, y in best[:8]])
