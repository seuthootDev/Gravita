import sys, numpy as np
from _t91v import *
st = tuple(map(int, sys.argv[1].split(',')))
g = gotmask([st])[0]
okb = (U >= .70) & (U <= .90); oks = (U >= .70) & (U <= .95)
for name, M, ok in (('star', W & g[None, :, :, None], oks), ('base', W & ~(W & g[None, :, :, None]), okb)):
    Ad = adapt(M); r1, r2, r3 = runlen(Ad, 1), runlen(Ad, 2), runlen(M, 3)
    w = np.where(M & ok & valid, np.minimum(np.minimum(r1, r2), r3), 0)
    idx = np.argsort(w.ravel())[::-1][:int(sys.argv[2]) if len(sys.argv) > 2 else 8]
    print(name, M.sum())
    for f in idx:
        i = np.unravel_index(f, w.shape)
        print('  w', w[i], 'd0/N0/N1', r1[i], r2[i], r3[i], 'A1', A1s[i[0]], 'd0', D0[i[1]], 'N0', N0s[i[2]], 'N1', N1s[i[3]], 'u', round(float(U[i]), 2))
