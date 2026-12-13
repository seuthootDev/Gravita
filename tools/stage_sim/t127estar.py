# T127e 별 자리(sim32): 본 맵 2 WIN 계획 중 별을 먹고 WIN하는 비율 0.1~0.4 칸.
import sys, numpy as np
import sim32, t127e_lay as Y, t127ex as X

lay = Y.main2(1); P = X.grid(42, 1, 10, 1)
o, cf = X.run2L(lay, P, 0); w = np.where(o['res'] == 1)[0]; Pw = P[w]
print('win plans', len(w))
for x in range(400, 1101, 40):
    for y in range(40, 721, 40):
        if np.hypot(x-Y.PM[0], y-Y.PM[1]) < 90 or np.hypot(x-Y.E[0], y-Y.E[1]) < 70 or np.hypot(x-Y.CH[0], y-Y.CH[1]) < 60: continue
        o2, _ = X.run2L(dict(lay, star=(float(x), float(y))), Pw, 0)
        g = ((o2['res'] == 1) & (o2['got'] > 0)).mean()
        if 0.08 <= g <= 0.4: print(x, y, 'star/win %.2f' % g, 'N1+N2', np.percentile((Pw[:, 0]+Pw[:, 2])[(o2['res'] == 1) & (o2['got'] > 0)], [0, 50, 100]))
