import sys, numpy as np, sim33 as S, t132d_lay as Y, t132d as T
k = int(sys.argv[1]) if len(sys.argv) > 1 else Y.ANSWER
for L in range(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])):
    w, As, Ns, r = T.tab2(Y.main2(k), L=L, As=range(150, 451, 3), maxf=1300)
    rows = [(int(a), int(Ns[w[i]].min()), int(Ns[w[i]].max())) for i, a in enumerate(As) if w[i].any()]
    print('L%3d WIN %4d hold %2d' % (L, w.sum(), w[:, -1].sum()), 'A', rows[0][0] if rows else '-', '-', rows[-1][0] if rows else '-', rows[::5][:8])
