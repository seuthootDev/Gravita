# T96n 흔들기: 후보(E,P,fan,Sn) 주변을 흔들어 "모으는 점(판정 RC) 비율"을 올린다(표본 n). 사용: python t96n_r.py "E:P:fan:Sn" <seed> [sec] [RC]
import sys, time, numpy as np, t96n as K, t96n_s as T
from scipy.ndimage import binary_dilation
W, H = 2000, 648
DRIFT = [bool(int(__import__("os").environ.get("T96N_DRIFT", 0)))]; ARR = [0.0]
def score(E, P, fan, Sn, sub, RC=34.0, cs=10):
    if not T.geom_ok(E, P, Sn, W, H): return 0, None
    l = T.lay(E, P, fan, Sn, (-9999, -9999), W, H); q = K.run(l, sub, maxf=3000, trace=True)
    tr = np.array([np.stack(t) for t in q['tr']]); x = tr[:, 0, :]; y = tr[:, 1, :]; nf = x.shape[0]
    fr = np.minimum(q['fr'], nf).astype(int); fr[q['res'] == 0] = nf; t = np.arange(nf)[:, None]; alive = t < fr[None, :]
    dE = np.hypot(x-E[0], y-E[1]); ex = np.argmax(dE < 30, axis=0); ok = (dE < 30).any(axis=0); post = t >= ex[None, :]
    dP = np.hypot(x-P[0], y-P[1]); da = np.abs((np.arctan2(y-P[1], x-P[0]) - np.radians(fan) + np.pi) % (2*np.pi) - np.pi)
    infan = (dP >= 92) & (dP < 280) & (da <= np.radians(40)); fan_t = np.where(infan & post & alive, t, nf).min(axis=0)
    hd = np.unwrap(np.arctan2(tr[:, 3, :], tr[:, 2, :]), axis=0); h0 = hd[np.clip(ex, 0, nf-1), np.arange(x.shape[1])]
    turned = np.abs(hd - h0[None, :]) >= np.radians(T.TURN)
    st = np.where(turned & post & alive & (t > fan_t[None, :]) & (t >= ex[None, :] + T.MINF), t, nf).min(axis=0)
    good = alive & (t >= st[None, :]) & ok[None, :]; pre = alive & post & (t < st[None, :])
    nx, ny = W//cs + 1, H//cs + 1; r = int(RC//cs); yy, xx = np.mgrid[-r:r+1, -r:r+1]; disk = (xx*xx + yy*yy) <= (RC/cs)**2
    G = np.zeros((ny, nx)); B = np.zeros((ny, nx))
    for k in range(x.shape[1]):
        for m, A in ((good[:, k], G), (pre[:, k], B)):
            if not m.any(): continue
            cx = (x[m, k]//cs).astype(int); cy = (y[m, k]//cs).astype(int); v = (cx >= 0) & (cx < nx) & (cy >= 0) & (cy < ny)
            M = np.zeros((ny, nx), bool); M[cy[v], cx[v]] = True; A += binary_dilation(M, disk)
    if DRIFT[0]:
        Dr = K.drift_rows(); qd = K.run(l, Dr, maxf=3000, trace=True); td = np.array([np.stack(t) for t in qd['tr']]); nfd = td.shape[0]
        frd = np.minimum(qd['fr'], nfd).astype(int); frd[qd['res'] == 0] = nfd; td_alive = np.arange(nfd)[:, None] < frd[None, :]
        xd = td[:, 0, :][td_alive]; yd = td[:, 1, :][td_alive]; cx = (xd//cs).astype(int); cy = (yd//cs).astype(int); v = (cx >= 0) & (cx < nx) & (cy >= 0) & (cy < ny)
        M = np.zeros((ny, nx), bool); M[cy[v], cx[v]] = True; B += 1e6*binary_dilation(M, disk)
    Y, X = np.mgrid[0:ny, 0:nx]*cs + cs//2
    bad = (B > 0.01*x.shape[1]) | (X < 1250) | (X > W-40) | (Y < 40) | (Y > H-40) | (np.hypot(X-Sn[0], Y-Sn[1]) < 150) | (np.hypot(X-P[0], Y-P[1]) < 110) | (np.hypot(X-E[0], Y-E[1]) < 120)
    G[bad] = 0; i = np.argmax(G); c2 = (int(X.ravel()[i]), int(Y.ravel()[i]))
    dd = np.hypot(x-c2[0], y-c2[1]) < RC; hit = (dd & good).any(axis=0); kk = np.argmax(dd & good, axis=0)
    v = tr[kk, 2:4, np.arange(x.shape[1])][hit]; ARR[0] = float(np.degrees(np.arctan2(np.median(v[:, 1]), np.median(v[:, 0])))) if hit.any() else 0.0
    return G.ravel()[i]/x.shape[1], c2
if __name__ == '__main__':
    p = sys.argv[1].split(':'); E, P = [tuple(map(float, v.split(','))) for v in p[:2]]; fan = float(p[2]); Sn = tuple(map(float, p[3].split(',')))
    seed = int(sys.argv[2]); sec = float(sys.argv[3]) if len(sys.argv) > 3 else 230; RC = float(sys.argv[4]) if len(sys.argv) > 4 else 34.0
    R, r0, w, C = K.entries(); sub = C[np.random.default_rng(5).choice(len(C), 300, replace=False)]
    rng = np.random.default_rng(seed); cur = (E, P, fan, Sn); cs_, cg = score(*cur, sub, RC); print('start %.3f' % cs_, cg); t0 = time.time(); it = 0; sc = 30.0
    while time.time() - t0 < sec:
        it += 1; E, P, fan, Sn = cur
        nE = (E[0]+rng.normal(0, sc), E[1]+rng.normal(0, sc)); nP = (P[0]+rng.normal(0, sc), P[1]+rng.normal(0, sc)); nf_ = fan + rng.normal(0, sc/2)
        nS = (Sn[0]+rng.normal(0, sc), Sn[1]+rng.normal(0, sc))
        m = rng.integers(0, 4); cand = [E, P, fan, Sn]; cand[m] = (nE, nP, nf_, nS)[m]
        s, g = score(*cand, sub, RC)
        if s > cs_: cs_, cg, cur = s, g, tuple(cand); print('%4d %.3f' % (it, s), 'E (%.0f,%.0f) P (%.0f,%.0f) fan %.0f Sun (%.0f,%.0f)' % (*cur[0], *cur[1], cur[2], *cur[3]), 'C2', g, flush=True)
    print('iters', it, 'best %.3f' % cs_, '"%.0f,%.0f:%.0f,%.0f:%.0f:%.0f,%.0f"' % (*cur[0], *cur[1], cur[2], *cur[3]), cg)
