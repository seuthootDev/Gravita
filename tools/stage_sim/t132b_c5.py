import sys, numpy as np, sim33, t132b_lay as T, t132b_ev as E
C = {'ship': (100.0, 552.4), 'v0': (170.7, -30.6), 'geo': {'p': (441.3, 515.3), 'r': 82.2, 'flip': 1.11, 'phase': 0.0}, 'bh': (796.9, 161.4), 'big': {'p': (989.1, 423.9), 'cls': 2}}
T.SHIP = C['ship']; T.V0 = C['v0']
G = tuple(float(v) for v in sys.argv[1].split(','))
c = dict(geo=C['geo'], bh=C['bh'], big=C['big'], G=G)
l = T.lay(**c); PER = 2*int(round(c['geo']['flip']*60))
D2 = (60, 100, 140, 180, 220, 260)
P, res, got, used = E.ev(l, PER, N1s=range(0, 25, 2), D2s=D2, N2s=range(0, 76, 1), Lstep=8)
if 's' in sys.argv[2:]: E.single(l, PER, Lstep=4, maxN=76)
for nm, kw in [('no big', dict(c, big=None)), ('no geo', dict(c, geo=None)), ('no bh', dict(c, bh=None))]:
    _, r2, _, _ = E.ev(T.lay(**kw), PER, N1s=range(0, 25, 2), D2s=D2, N2s=range(0, 76, 2), Lstep=8, verbose=False); print(nm, 'WIN', (r2 == 1).sum())
