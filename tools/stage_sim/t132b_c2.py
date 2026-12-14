import sys, numpy as np, sim33, t132b_lay as T, t132b_ev as E
G = tuple(float(v) for v in sys.argv[1].split(','))
c = dict(geo=dict(p=(439.3, 249.7), r=62.98, flip=0.8, phase=0.0), bh=(782.5, 360.4), big=dict(p=(1286.1, 464.4), cls=2), G=G)
l = T.lay(**c); PER = 96
E.ev(l, PER, N1s=range(0, 41, 1), D2s=(120, 150, 180, 210), N2s=range(0, 97, 2), Lstep=6)
if len(sys.argv) > 2: E.single(l, PER, Lstep=4)
