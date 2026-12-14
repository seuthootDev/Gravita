import sys, numpy as np, t132b_rs4 as R4, t132b_rs2 as R2
dy = 250
c = {'ship': (100.0, 200+dy), 'v0': (150.0, 0.0), 'geo': {'p': (501.8, 254.7+dy), 'r': 80.2, 'flip': 1.09, 'phase': 0.0}, 'bh': (766.4, 389.4+dy), 'big': {'p': (1025.1, 173.8+dy), 'cls': 2}}
H, P, nL, nN = R4.grid(c); o = R2.score(H, P, c, nL, nN)
Hb, _, _, _ = R4.grid(c, bh=None); Hp, _, _, _ = R4.grid(c, big=None); Hg, _, _, _ = R4.grid(c, geo=None)
for t in o[:40]:
    cx, cy = (t[6]-10)//20, (t[7]-10)//20; n = H[cy, cx].sum()
    print(t, round(Hb[cy, cx].sum()/n, 2), round(Hp[cy, cx].sum()/n, 2), round(Hg[cy, cx].sum()/n, 2))
