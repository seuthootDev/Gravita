# 벡터 폭: W[a,d0,N0,N1] (A1 cube) + 별 got[d0,N0] (A1 전 궤적, 프레임 < CUT) → 별/기본 폭 (adapt A1 ±8)
import sys, os, numpy as np, sim33
from _t91q import lay, L
z = np.load('_t91all.npz'); W, U, A1s = z['W'], z['U'], z['A1s']
D0 = np.arange(0, 61); N0s = np.arange(1, 17); N1s = np.arange(34 - 34, 60)
def runlen(M, ax):
    M = np.moveaxis(M, ax, -1); f = np.zeros(M.shape, np.int16); b = np.zeros(M.shape, np.int16); n = M.shape[-1]
    for i in range(n): f[..., i] = np.where(M[..., i], (f[..., i-1] if i else 0) + 1, 0)
    for i in range(n-1, -1, -1): b[..., i] = np.where(M[..., i], (b[..., i+1] if i < n-1 else 0) + 1, 0)
    return np.moveaxis(np.where(M, f + b - 1, 0), -1, ax)
def adapt(M):
    out = np.zeros_like(M)
    for a in range(M.shape[0]): out[a] = M[max(0, a-8):a+9].any(0)
    return out
def widths(M, ok, valid):
    Ad = adapt(M)
    w = np.minimum(np.minimum(runlen(Ad, 1), runlen(Ad, 2)), runlen(M, 3))
    w = np.where(M & ok & valid, w, 0)
    return w
valid = np.zeros(W.shape, bool); valid[8:-8] = True   # A1 창 안쪽만
CUT = int(os.environ.get('CUT', 448))
def gotmask(stars):
    Dg, Ng = (x.ravel() for x in np.meshgrid(D0, N0s, indexing='ij'))
    r = sim33.run(lay(star=None), L + Dg, L + Dg + Ng, L=L, maxf=CUT, trace=True)
    X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']])
    out = []
    for (x, y) in stars:
        out.append((np.hypot(X - x, Y - y) < sim33.STAR_R - 1).any(0).reshape(len(D0), len(N0s)))
    return out
def best(w):
    i = np.unravel_index(np.argmax(w), w.shape); return int(w[i]), (int(A1s[i[0]]), int(D0[i[1]]), int(N0s[i[2]]), int(N1s[i[3]]), round(float(U[i]), 2))
if __name__ == '__main__':
    x0, x1, sx = map(int, sys.argv[1].split(',')); y0, y1, sy = map(int, sys.argv[2].split(','))
    stars = [(x, y) for x in range(x0, x1, sx) for y in range(y0, y1, sy)]
    G = gotmask(stars); okb = (U >= .70) & (U <= .90); oks = (U >= .70) & (U <= .95)
    res = []
    for st, g in zip(stars, G):
        S = W & g[None, :, :, None]
        if S.sum() == 0: continue
        sw = widths(S, oks, valid); ws, ps = best(sw)
        if ws < 6: continue
        bw = widths(W & ~S, okb, valid); wb, pb = best(bw)
        res.append((min(ws, wb), ws, wb, round(S.sum() / W.sum(), 2), st, ps, pb))
    res.sort(key=lambda r: (-r[0], -r[1]))
    for r in res[:int(os.environ.get('TOP', 20))]: print(r)
    print(len(stars), len(res))
