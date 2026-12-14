import sys, numpy as np, sim33, t132b_lay as T, t132b_ev as E
G = tuple(float(v) for v in sys.argv[1].split(','))
c = {'geo': {'p': (501.8, 254.7), 'r': 80.2, 'flip': 1.09, 'phase': 0.0}, 'bh': (766.4, 389.4), 'big': {'p': (1025.1, 173.8), 'cls': 2}}
l = T.lay(**c, G=G); PER = 2*int(round(c['geo']['flip']*60))
P, res, got, used = E.ev(l, PER, N1s=range(0, 25, 2), D2s=(60, 90, 120, 150, 180), N2s=range(0, 76, 1), Lstep=8)
if len(sys.argv) > 2: E.single(l, PER, Lstep=4, maxN=76)
l2 = T.lay(**dict(c, big=None), G=G); P2, r2, _, _ = E.ev(l2, PER, N1s=range(0, 25, 2), D2s=(60, 90, 120, 150, 180), N2s=range(0, 76, 2), Lstep=8, verbose=False); print('no big WIN', (r2 == 1).sum())
l3 = T.lay(**dict(c, geo=None), G=G); P3, r3, _, _ = E.ev(l3, PER, N1s=range(0, 25, 2), D2s=(60, 90, 120, 150, 180), N2s=range(0, 76, 2), Lstep=8, verbose=False); print('no geo WIN', (r3 == 1).sum())
