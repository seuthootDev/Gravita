import sys, numpy as np, sim33, t132b_lay as T, t132b_ev as E
G = tuple(float(v) for v in sys.argv[1].split(','))
c = dict(geo=dict(p=(439.3, 249.7), r=62.98, flip=0.8, phase=0.0), bh=(782.5, 360.4), big=dict(p=(1286.1, 464.4), cls=2), G=G)
l = T.lay(**c); PER = 96
P, res, got, used = E.ev(l, PER, N1s=range(0, 31, 1), D2s=(60, 90, 120, 150, 180), N2s=range(0, 76, 1), Lstep=8)
E.single(l, PER, Lstep=4, maxN=76)
