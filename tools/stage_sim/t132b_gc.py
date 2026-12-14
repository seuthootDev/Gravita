import sys, numpy as np, sim33, t132b_lay as T, t132b_rs as R
c = dict(geo=dict(p=(439.3, 249.7), r=62.98, flip=float(sys.argv[1]), phase=0.0), bh=(782.5, 360.4), big=dict(p=(1286.1, 464.4), cls=2))
l = T.lay(**c); PER = 2*int(round(c['geo']['flip']*60))
Ls = range(0, PER, 4); N1s = range(0, 42, 3); N2s = range(0, 96, 4)
H, P = R.cells(l, PER, Ls, N1s, [150, 180], N2s)
o = R.score(H, P, l, len(Ls), len(N1s))
l2 = T.lay(**dict(c, big=None)); H2, _ = R.cells(l2, PER, Ls, N1s, [150, 180], N2s)
o2 = []
for t in o:
    cx, cy = (t[5]-10)//20, (t[6]-10)//20
    nb = int(H2[cy, cx].sum())
    o2.append(t + (nb,))
o2.sort(key=lambda t: (t[7], -t[4]))
for t in o2[:30]: print(t)
