# T96n 태양 단계 붙이기: E·요정(고리)·fan 고정, 태양 자리 격자 → "요정 고리(진행 방향 40° 넘게 돎) 뒤 태양 220 안을 지나 다시 40° 넘게 돈 뒤"만 지나는 칸에 모으는 점(판정 34, 흘러가는 퍼즐 길 피함).
#  사용: T96N_W=2080 python t96n_sun.py [x0 x1 y0 y1 step]
import os, sys, time, numpy as np, t96n as K, t96n_s as T
from scipy.ndimage import binary_dilation
W = int(os.environ.get('T96N_W', 2000)); H = 648; RC = 34.0; SD = 220.0
E, P, fan = (1803, 252), (1917, 166), 214.0
def trace(l, R, maxf=3000):
    q = K.run(l, R, maxf=maxf, trace=True); tr = np.array([np.stack(t) for t in q['tr']]); nf = tr.shape[0]
    fr = np.minimum(q['fr'], nf).astype(int); fr[q['res'] == 0] = nf; return tr, np.arange(nf)[:, None] < fr[None, :]
def score(Sn, sub, Dr, cs=10):
    l = T.lay(E, P, fan, Sn, (-9999, -9999), W, H); tr, alive = trace(l, sub); x = tr[:, 0, :]; y = tr[:, 1, :]; nf = x.shape[0]; n = x.shape[1]; t = np.arange(nf)[:, None]
    dE = np.hypot(x-E[0], y-E[1]); ex = np.argmax(dE < 30, axis=0); ok = (dE < 30).any(axis=0); post = t >= ex[None, :]
    hd = np.unwrap(np.arctan2(tr[:, 3, :], tr[:, 2, :]), axis=0); h0 = hd[np.clip(ex, 0, nf-1), np.arange(n)]
    st = np.where((np.abs(hd - h0[None, :]) >= np.radians(40)) & post & alive, t, nf).min(axis=0)
    dS = np.hypot(x-Sn[0], y-Sn[1]); su = np.where((dS < SD) & alive & (t >= st[None, :]), t, nf).min(axis=0)
    h1 = hd[np.clip(su, 0, nf-1), np.arange(n)]; s2 = np.where((np.abs(hd - h1[None, :]) >= np.radians(40)) & alive & (t >= su[None, :]) & (su[None, :] < nf), t, nf).min(axis=0)
    good = alive & (t >= s2[None, :]) & ok[None, :]; pre = alive & post & (t < s2[None, :])
    nx, ny = W//cs + 1, H//cs + 1; r = int(RC//cs); yy, xx = np.mgrid[-r:r+1, -r:r+1]; disk = (xx*xx + yy*yy) <= (RC/cs)**2
    G = np.zeros((ny, nx)); B = np.zeros((ny, nx))
    def add(xs, ys, A, w=1.0):
        cx = (xs//cs).astype(int); cy = (ys//cs).astype(int); v = (cx >= 0) & (cx < nx) & (cy >= 0) & (cy < ny)
        M = np.zeros((ny, nx), bool); M[cy[v], cx[v]] = True; A += w*binary_dilation(M, disk)
    for k in range(n):
        if good[:, k].any(): add(x[good[:, k], k], y[good[:, k], k], G)
        if pre[:, k].any(): add(x[pre[:, k], k], y[pre[:, k], k], B)
    td, ad = trace(l, Dr); add(td[:, 0, :][ad], td[:, 1, :][ad], B, 1e6)
    Y, X = np.mgrid[0:ny, 0:nx]*cs + cs//2
    bad = (B > 0.01*n) | (X < 1250) | (X > W-40) | (Y < 40) | (Y > H-40) | (np.hypot(X-Sn[0], Y-Sn[1]) < 150) | (np.hypot(X-P[0], Y-P[1]) < 110) | (np.hypot(X-E[0], Y-E[1]) < 120)
    G[bad] = 0; i = np.argmax(G); c2 = (int(X.ravel()[i]), int(Y.ravel()[i]))
    dd = (np.hypot(x-c2[0], y-c2[1]) < RC) & good; hit = dd.any(axis=0); kk = np.argmax(dd, axis=0)
    v = tr[kk, 2:4, np.arange(n)][hit]; arr = float(np.degrees(np.arctan2(np.median(v[:, 1]), np.median(v[:, 0])))) if hit.any() else 0.0
    return G.ravel()[i]/n, c2, arr, float((su < nf).mean())
if __name__ == '__main__':
    a = [int(v) for v in sys.argv[1:6]] if len(sys.argv) > 5 else [1300, W-80, 80, 570, 30]
    R, r0, w, C = K.entries(); sub = C[np.random.default_rng(5).choice(len(C), 200, replace=False)]; Dr = K.drift_rows(); t0 = time.time(); out = []
    for sx in range(a[0], a[1]+1, a[4]):
        for sy in range(a[2], a[3]+1, a[4]):
            Sn = (sx, sy)
            if np.hypot(sx-P[0], sy-P[1]) < 222 or np.hypot(sx-E[0], sy-E[1]) < 140: continue
            s, c2, arr, sun = score(Sn, sub, Dr); out.append((s, Sn, c2, arr, sun))
            if time.time() - t0 > 270: break
        if time.time() - t0 > 270: break
    out.sort(key=lambda t: -t[0]); print('evaluated', len(out), 'time %.0f' % (time.time()-t0))
    for s, Sn, c2, arr, sun in out[:10]: print('%.3f Sun %s c2 %s arr %.0f nearSun %.2f' % (s, Sn, c2, arr, sun))
