import numpy as np, sim33, importlib, t132h_lay as Y, t132h_x as X
base = dict(Y.LASER)
for dr in (0, 20, 40):
  for da in (-10, 0, 10):
    Y.LASER = dict(base, reach=base['reach']+dr, aim=base['aim']+da)
    X.Y_ = lambda: Y
    W, Ls, As, Ns = X.m2grid(Y.ANSWER, Ls=range(0, 300, 3), As=range(0, 151, 6))
    w1 = 0
    for L in range(0, 300, 3):
        o = sim33.run(Y.main1(room=False), [L], [L], L=L, maxf=L+700); w1 += o['res'][0] == 17
    print(dr, da, 'm2 Lwin %.2f' % W.any((1,2)).mean(), 'WIN', W.sum(), 'm1 %.2f' % (w1/100))
