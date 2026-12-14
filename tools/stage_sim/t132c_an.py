import numpy as np, sim33, t132c_lay as T, t132c_ch as C, sys
F = float(sys.argv[1]) if len(sys.argv) > 1 else 0.6
l = T.lay(fuel=F, sun=dict(T.SUN, period=0))
P, wf, r1 = C.first(l)
Q, r = C.full(l, P, wf, cs=(0, 12, 24, 36), n2s=range(0, 41, 2))
w = r['res'] == 1
fw = {}
for i in sorted(set(Q[w, 0].tolist())):
    m = (Q[:, 0] == i)
    rows = []
    for c in (0, 12, 24, 36):
        mm = m & (Q[:, 1] == c) & w
        rows.append((int(Q[mm, 2].min()), int(Q[mm, 2].max())) if mm.any() else None)
    print(tuple(P[i]), 'wf', wf[i], rows)
