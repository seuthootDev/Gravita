import sys, os, numpy as np
z = np.load(os.environ.get('IN', '_t92all.npz')); W, S, U, A1s = z['W'], z['S'], z['U'], z['A1s']
from t132s92 import D0, N0s, N1s
def runlen(M, ax):
    M = np.moveaxis(M, ax, -1); f = np.zeros(M.shape, np.int16); b = np.zeros(M.shape, np.int16); n = M.shape[-1]
    for i in range(n): f[..., i] = np.where(M[..., i], (f[..., i-1] if i else 0) + 1, 0)
    for i in range(n-1, -1, -1): b[..., i] = np.where(M[..., i], (b[..., i+1] if i < n-1 else 0) + 1, 0)
    return np.moveaxis(np.where(M, f + b - 1, 0), -1, ax)
def adapt(M):
    out = np.zeros_like(M)
    for a in range(M.shape[0]): out[a] = M[max(0, a-AD):a+AD+1].any(0)
    return out
AD = int(os.environ.get("AD", 8))
valid = np.zeros(W.shape, bool); valid[8:-8] = True
umin = float(os.environ.get('UMIN', 0.4))
for name, M in (('star', S), ('base', W & ~S)):
    Ad = adapt(M); r1, r2, r3 = runlen(Ad, 1), runlen(Ad, 2), runlen(M, 3)
    w = np.where(M & valid & (U >= umin), np.minimum(np.minimum(r1, r2), r3), 0)
    print(name, M.sum())
    for f in np.argsort(w.ravel())[::-1][:int(sys.argv[1]) if len(sys.argv) > 1 else 10]:
        i = np.unravel_index(f, w.shape)
        print('  w', w[i], 'd0/N0/N1', r1[i], r2[i], r3[i], 'A1', A1s[i[0]], 'd0', D0[i[1]], 'N0', N0s[i[2]], 'N1', N1s[i[3]], 'u', round(float(U[i]), 2))
    if name == 'star':
        i = (list(A1s).index(284), 10, 10 - 1, 26 - 5)
        print('  saved: d0/N0/N1', r1[i], r2[i], r3[i])
