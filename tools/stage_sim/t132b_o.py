import sys, numpy as np, sim33, t132b_lay as T
l = T.lay()
PER = 2*int(round(T.GEO['flip']*60))
P = np.array([(L, n1, d2, n2) for L in range(0, PER, 6) for n1 in range(0, 44, 4) for d2 in [160, 200, 240] for n2 in range(0, 92, 4)])
res = np.zeros(len(P), int)
for L in range(0, PER, 6):
    m = P[:, 0] == L; q = P[m]
    r = sim33.run(l, np.full(len(q), L+10), L+10+q[:, 1], A2=L+q[:, 2], B2=L+q[:, 2]+q[:, 3], L=L, maxf=1300)
    res[m] = r['res']
u, c = np.unique(res, return_counts=True); print(dict(zip(u, c)))
for L in range(0, PER, 12):
    m = P[:, 0] == L; print(L, dict(zip(*np.unique(res[m], return_counts=True))))
