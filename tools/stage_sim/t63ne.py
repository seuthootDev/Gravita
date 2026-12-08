# T63(나) 웜홀 입구 자리 x 폭풍 자리: A2마다 이기는 길이 수(폭)를 넓히는 자리 찾기(궤적 기반, 출구 뒤는 근사 = 입구 닿으면 WIN).
import numpy as np, t63n as T
from sim9 import HB, HULL_R, REACH
from sim10 import WH_R
X, Y, al, o = T.traces()
out = []
import sys
for ex in range(*map(int, sys.argv[1].split(','))):
    for ey in range(80, 230, 12):
        if np.hypot(ex - 697, ey - 317) < 100 + 22 + 25: continue
        te = T.first_hit(X, Y, al, (ex, ey), WH_R + REACH); idx = np.where(te < 10**6)[0]
        if len(idx) < 150: continue
        fm = int(te[idx].max()) + 1; Xs, Ys = X[:fm, idx], Y[:fm, idx]; Al = np.ones_like(Xs, bool)
        for st in [None] + [(sx, sy) for sx in range(780, 940, 16) for sy in range(100, 300, 16)]:
            if st is not None:
                if np.hypot(st[0] - ex, st[1] - ey) < 40 + 22 + 50 or np.hypot(st[0] - 697, st[1] - 317) < 100 + 40 + 25: continue
                ts = np.full(T.N, 10**6); ts[idx] = T.first_hit(Xs, Ys, Al, st, 40 * HB + HULL_R)
                W = (te < ts) & (te < 10**6); k = 1 - W.sum() / max(1, (te < 10**6).sum())
                if k < 0.12: continue
            else:
                W = te < 10**6; k = 0
            _, best, hold = T.score(np.where(W, te, 10**6))
            if best < 90: continue
            wid = [W[(T.A2 == a) & (T.Ln != 999)].sum() for a in T.A2S]; wid = [w for w in wid if w >= 3]
            out.append((round(float(np.median(wid)), 1), best, int(W.sum()), round(k, 2), ex, ey, st))
out.sort(key=lambda r: (-r[0], -r[1]))
for r in [r for r in out if r[6] is None][:5]: print(r)
for r in [r for r in out if r[6] is not None][:25]: print(r)
