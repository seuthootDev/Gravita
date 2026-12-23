import sys, json, numpy as np, t152d_g as g
from t147d_join import rl
o, l, S = json.load(open(sys.argv[1]))[0]; T=int(round(l['fuel']*60))
A=np.arange(0, 151, 3); N=np.arange(2, T + 1, 2); a, n = [x.ravel() for x in np.meshgrid(A, N, indexing='ij')]; Ls = np.arange(0, g.PER, 1)
w = (g.go(l, g.fl_((Ls, a, n, a*0, a*0)))['res'] == 1).reshape(len(Ls), len(A), len(N)); R = rl(w, 0, True)
print('L-run hist', np.bincount(np.minimum(R[w], 25))); m = R >= 6; print('cells>=6', m.sum(), 'L runs', ''.join('#' if x else '.' for x in m.any((1,2))[::6]))
for L0 in np.flatnonzero(m.any((1,2)))[::10]: j,k = np.argwhere(m[L0])[0]; print(L0, A[j], N[k], R[L0,j,k])
np.save('_t152d_w2.npy', w)
