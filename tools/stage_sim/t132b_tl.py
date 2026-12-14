import sys, numpy as np, sim33, t132b_lay as T, t132b_tab as TB
l = T.lay(G=T.G)
for L in [int(x) for x in sys.argv[1].split(',')]:
    P, res, used, got = TB.grid(l, [L], N1s=range(0, 30, 2), D2s=range(120, 281, 20), N2s=range(0, 75, 1))
    W = res == 1
    print('L', L, 'WIN', W.sum())
    for d2 in range(120, 281, 20):
        m = W & (P[:, 2] == d2)
        if m.any(): print('  d2', d2, ' '.join('%d:%d-%d' % (n1, P[m & (P[:, 1] == n1), 3].min(), P[m & (P[:, 1] == n1), 3].max()) for n1 in sorted(set(P[m, 1]))))
