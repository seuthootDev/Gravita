import sys, numpy as np, sim33, t132b_lay as T, t132b_ev as E
C = {
 'a': dict(geo=dict(p=(472.4, 150.4), r=88.64, flip=1.65, phase=0.0), bh=(684.4, 333.8), big=dict(p=(966.5, 580.8), cls=2), G=(1350, 370)),
 'b': dict(geo=dict(p=(472.4, 150.4), r=88.64, flip=1.65, phase=0.0), bh=(684.4, 333.8), big=dict(p=(966.5, 580.8), cls=2), G=(1210, 530)),
 'c': dict(geo=dict(p=(439.3, 249.7), r=62.98, flip=1.49, phase=0.0), bh=(782.5, 360.4), big=dict(p=(1286.1, 464.4), cls=2), G=(930, 510)),
 'd': dict(geo=dict(p=(533.0, 177.1), r=68.5, flip=1.89, phase=0.0), bh=(822.0, 269.3), big=dict(p=(1201.5, 303.1), cls=2), G=(970, 570)),
}
k = sys.argv[1]; c = C[k]; l = T.lay(**c)
PER = 2*int(round(c['geo']['flip']*60))
E.ev(l, PER)
if len(sys.argv) > 2: E.single(l, PER)
