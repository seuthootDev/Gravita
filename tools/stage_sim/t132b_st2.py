import sys, numpy as np, sim33, t132b_lay as T, t132b_tab as TB
S = tuple(float(v) for v in sys.argv[1].split(','))
l = T.lay(G=T.G, star=S); L = 104
P, res, used, got = TB.grid(l, [L], N1s=range(0, 30, 2), D2s=range(140, 261, 20), N2s=range(0, 75, 1))
W = res == 1; Sg = W & got
print('WIN', W.sum(), 'star', Sg.sum(), 'ratio %.2f' % (Sg.sum()/W.sum()))
for d2 in range(140, 261, 20):
    m = Sg & (P[:, 2] == d2)
    if m.any(): print('  d2', d2, ' '.join('%d:%d-%d' % (n1, P[m & (P[:, 1] == n1), 3].min(), P[m & (P[:, 1] == n1), 3].max()) for n1 in sorted(set(P[m, 1]))))
# 전체 L 별/WIN
P2, r2, u2, g2 = TB.grid(l, range(0, 3120, 13), N2s=range(0, 75, 2)); W2 = r2 == 1
print('all L: WIN', W2.sum(), 'star', (W2 & g2).sum(), 'ratio %.2f' % ((W2 & g2).sum()/W2.sum()))
