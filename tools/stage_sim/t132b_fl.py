import sys, numpy as np, sim33, t132b_lay as T, t132b_ev as E
base = dict(geo=dict(p=(439.3, 249.7), r=62.98, flip=1.49, phase=0.0), bh=(782.5, 360.4), big=dict(p=(1286.1, 464.4), cls=2), G=(930, 510))
for fl in [float(x) for x in sys.argv[1].split(',')]:
    c = dict(base); c['geo'] = dict(base['geo'], flip=fl); l = T.lay(**c); PER = 2*int(round(fl*60))
    P, res, got, used = E.ev(l, PER, D2s=(150, 180), N2s=range(0, 97, 3), Lstep=2, verbose=False)
    W = res == 1; okL = sorted(set(P[W, 0]))
    n1f = [len(set(P[W & (P[:, 0] == L), 1])) / 21 for L in okL]
    print(fl, 'PER', PER, 'okL %.2f' % (len(okL) / len(range(0, PER, 2))), 'N1frac mean %.2f' % np.mean(n1f), 'WIN', W.sum(), flush=True)
