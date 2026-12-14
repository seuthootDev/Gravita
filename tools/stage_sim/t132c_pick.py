import numpy as np, sim33, t132c_lay as T, t132c_tl as TL
F = 0.4
T.TANKER = dict(p=(1160.0, 575.0), kind='tanker', aim=16.7, reach=260.0, period=300, phase=0.0)
T.SEAL = dict(p=(1130.0, 566.0), kind='shell', aim=16.7, reach=290.0, period=240, phase=0.0)
l = T.lay(fuel=F); P, wf = TL.ctrls(l)
Ls = list(range(0, 900, 6))
W, cap, seal = TL.sweep(l, P, wf, Ls)
Wn, _, _ = TL.sweep(T.lay(fuel=F, tanker=None), P, wf, Ls)
cand = []
for li in range(len(Ls)):
    for j in range(len(P)):
        nn = np.where(W[li, j] & cap[li, j])[0]
        if len(nn) < 4 or Wn[li, j].any(): continue
        nb = sum(W[(li+d) % len(Ls), j].any() for d in (-1, 1))
        cand.append((len(nn) + 3*nb, Ls[li], tuple(int(x) for x in P[j]), int(wf[j]), (int(nn.min())*2, int(nn.max())*2)))
cand.sort(key=lambda c: -c[0])
for c in cand[:15]: print(c)
