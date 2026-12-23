import numpy as np, t152j_lay as Y, t152j_g as g
l0, S, R = Y.load(); l = Y.full(l0, R); X = g.X_(l0, 1000); P = g.g.fl_(X)
q0 = g.go(l0, P); r0 = q0['res'] == 1; v = g.spd(l0, P, r0); wf = Y.go(l, P)['res'] == 1
for lo, hi in [(0, 300), (300, 330), (330, 345), (345, 352), (352, 360), (360, 366), (366, 999)]:
    m = r0 & (v >= lo) & (v < hi); print(lo, hi, int(m.sum()), 'fullwin', round(float(wf[m].mean()) if m.any() else 0, 3))
print('full wins not reaching worm', int((wf & ~r0).sum()))
