import numpy as np, t132b_lay as T, t132b_tab as TB, _inb_s92p as B
for nm, ast in [('old', None), ('new', B.shifted(39))]:
    l = T.lay(G=T.G, ast=ast); Ls = list(range(0, 3120, 13))
    P, res, used, got = TB.grid(l, Ls, N2s=range(0, 75, 2)); W = res == 1
    print(nm, 'okL', len(set(P[W, 0])), '/', len(Ls), 'WIN', int(W.sum()))
