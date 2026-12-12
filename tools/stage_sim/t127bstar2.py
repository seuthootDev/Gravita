# T127b 별 자리(정확): 칸마다 별을 먹고 WIN인 (A, N) — 기본(N 26~28 어느 A든)은 안 먹어야.
import numpy as np, sim32, t127b_lay as Y
As = np.arange(0, 101, 4); Ns = np.arange(1, 37)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
res = []
for x in range(330, 860, 12):
    for y in range(200, 520, 12):
        if min(np.hypot(x-q[0], y-q[1]) for q in (Y.G, Y.PMO, Y.BH)) < 75: continue
        o = sim32.run(dict(Y.main2(Y.ANSWER), star=(x, y)), AA, AA+NN, L=0, maxf=900)
        g = (o['res'] == 1) & (o['got'] > 0)
        if g.sum() < 10 or g[(NN >= 26) & (NN <= 28)].any(): continue
        ns = np.unique(NN[g]); res.append((len(ns), int(g.sum()), x, y, int(ns.min()), int(ns.max()), int(AA[g].min()), int(AA[g].max())))
res.sort(reverse=True)
for r in res[:20]: print(r)
