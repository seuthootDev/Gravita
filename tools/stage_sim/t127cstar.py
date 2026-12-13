# T127c 별 자리(정확): 칸마다 별을 먹고 WIN인 (A, N). 기본 해법(A 190, N 28)은 안 먹어야. 기본 frame = MAIN2 시작 기준 A(출발 L=0).
import numpy as np, sim32, t127c_lay as Y
As = np.arange(150, 236, 3); Ns = np.arange(1, 37)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
BA, BN = 190, 28
res = []
for x in range(400, 1110, 14):
    for y in range(60, 600, 14):
        if min(np.hypot(x-q[0], y-q[1]) for q in (Y.G, Y.PM)) < 80: continue
        o = sim32.run(dict(Y.main2(Y.ANSWER), star=(x, y)), np.r_[BA, AA], np.r_[BA+BN, AA+NN], L=0, maxf=1500)
        g = (o['res'][1:] == 1) & (o['got'][1:] > 0)
        if o['got'][0] > 0 or g.sum() < 20: continue
        w = int((o['res'][1:] == 1).sum())
        res.append((int(g.sum()), round(g.sum()/w, 2), x, y, 'A', int(AA[g].min()), int(AA[g].max()), 'N', int(NN[g].min()), int(NN[g].max())))
res.sort(key=lambda r: -r[0])
for r in res[:25]: print(r)
