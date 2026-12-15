import sys, os, numpy as np
z = np.load('_t91hit.npz'); W = z['W']; U = z['U']; shp = tuple(z['shape'])
HIT = np.unpackbits(z['HIT'], axis=-1)[..., :shp[-1]].astype(bool)
C = 8
def runlen(M, ax):
    M = np.moveaxis(M, ax, -1); f = np.zeros(M.shape, int); b = np.zeros(M.shape, int)
    n = M.shape[-1]
    for i in range(n):
        f[..., i] = np.where(M[..., i], (f[..., i-1] if i else 0) + 1, 0)
    for i in range(n-1, -1, -1):
        b[..., i] = np.where(M[..., i], (b[..., i+1] if i < n-1 else 0) + 1, 0)
    return np.moveaxis(np.where(M, f + b - 1, 0), -1, ax)
def score(M, ok):
    w = np.minimum(np.minimum(runlen(M, 0), runlen(M, 1)), runlen(M, 2))
    w = np.where(ok, np.minimum(w, 12), 0)
    i = np.unravel_index(np.argmax(w), w.shape)
    return int(w[i]), i
if __name__ == "__main__":
    okb = (U >= 0.55) & (U <= 0.92); oks = (U >= 0.55) & (U <= 0.95)
    out = []
    for gx in range(4, shp[3]-3):
        for gy in range(4, shp[4]-3):
            h = HIT[..., gx, gy]
            S = W & h
            if S.sum() < 50: continue
            ss, si = score(S, oks)
            if ss < 6: continue
            bs, bi = score(W & ~h, okb)
            out.append((min(ss, bs), ss, bs, round(S.sum() / W.sum(), 2), (gx*C+C//2, gy*C+C//2), si, bi))
    out.sort(key=lambda r: (-r[0], -r[1]))
    for r in out[:40]: print(r)
    print(len(out))
