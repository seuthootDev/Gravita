import numpy as np, sim33, t132b_lay as T
l = T.lay(bh=None, big=None)
for L in [50, 75, 100, 125]:
  for N in [0, 20]:
    r = sim33.run(l, [L+10], [L+10+N], L=L, maxf=900, trace=True)
    X = np.array([t[0] for t in r['tr']])[:, 0]; Y = np.array([t[1] for t in r['tr']])[:, 0]
    print(L, N, r['res'][0], ' '.join('(%d,%d)' % (X[k], Y[k]) for k in range(0, min(len(X), r['fr'][0]-L), 30)))
