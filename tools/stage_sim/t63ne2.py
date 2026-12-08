# T63(나) 입구 고정, 폭풍이 긴 쪽 끝만 자르는 자리(폭 유지)
import sys, numpy as np, t63n as T
from sim9 import HB, HULL_R, REACH
from sim10 import WH_R
X, Y, al, o = T.traces()
for E in [tuple(map(int, a.split(','))) for a in sys.argv[1:]]:
    te = T.first_hit(X, Y, al, E, WH_R + REACH); idx = np.where(te < 10**6)[0]
    fm = int(te[idx].max()) + 1; Xs, Ys = X[:fm, idx], Y[:fm, idx]; Al = np.ones_like(Xs, bool)
    W0 = te < 10**6; out = []
    for sx in range(600, 1000, 12):
        for sy in range(40, 420, 12):
            st = (sx, sy)
            if np.hypot(sx - E[0], sy - E[1]) < 40 + 22 + 50 or np.hypot(sx - 697, sy - 317) < 100 + 40 + 25 or T.bad_zone(st): continue
            ts = np.full(T.N, 10**6); ts[idx] = T.first_hit(Xs, Ys, Al, st, 40 * HB + HULL_R)
            W = W0 & (te < ts); k = 1 - W.sum() / W0.sum()
            if k < 0.05: continue
            _, best, hold = T.score(np.where(W, te, 10**6))
            if best < 90: continue
            wid = [W[(T.A2 == a) & (T.Ln != 999)].sum() for a in T.A2S]; wid = [w for w in wid if w >= 3]
            kill = W0 & ~W; side = []
            for a in np.unique(T.A2[kill]):
                m = (T.A2 == a) & W0 & (T.Ln != 999); ls = T.Ln[m]; kl = T.Ln[m & kill]
                if len(ls) > 1 and len(kl): side.append((kl.mean() - ls.min()) / max(1, ls.max() - ls.min()))
            out.append((round(float(np.median(wid)), 1), best, int(W.sum()), round(k, 2), round(float(np.mean(side)), 2) if side else -1, st))
    out.sort(key=lambda r: (-r[0], -r[3]))
    print('E', E, 'W0', int(W0.sum())); [print(' ', r) for r in out[:12]]
