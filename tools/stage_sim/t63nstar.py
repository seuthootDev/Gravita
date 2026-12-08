# T63(나) 별 자리: 입구(E) 전 구간에서 별을 먹고 입구에 닿는 입력. 별 창(A2 연속, 길이 1개 이상) ≥ 20프레임 & 기본보다 좁게.
import sys, numpy as np, t63n as T
from sim9 import HB, HULL_R, REACH
from sim10 import WH_R
E = (792, 140); ST = (624, 124)
X, Y, al, o = T.traces()
te = T.first_hit(X, Y, al, E, WH_R + REACH); ts = T.first_hit(X, Y, al, ST, 40 * HB + HULL_R)
W = (te < ts) & (te < 10**6); idx = np.where(W)[0]; fm = int(te[idx].max()) + 1
Xs, Ys = X[:fm, idx], Y[:fm, idx]; Fm = np.arange(fm)[:, None]; val = Fm < te[idx][None, :]
out = []
for sx in range(380, 1000, 12):
    for sy in range(60, 600, 12):
        if T.bad_zone((sx, sy)) or np.hypot(sx - 697, sy - 317) < 100 + 16 + 12 or np.hypot(sx - 258, sy - 255) < 62 + 30: continue
        if np.hypot(sx - ST[0], sy - ST[1]) < 40 + 16 + 12 or np.hypot(sx - E[0], sy - E[1]) < 60: continue
        g = ((np.hypot(Xs - sx, Ys - sy) < 16 + REACH) & val).any(0)
        Ws = np.zeros(T.N, bool); Ws[idx] = g
        frac = Ws.sum() / W.sum()
        if frac < 0.15 or frac > 0.6: continue
        good = np.array([Ws[(T.A2 == a) & (T.Ln != 999)].sum() >= 1 for a in T.A2S])
        best = max([(e - s + 1) * 2 for s, e in T.runs(good)], default=0)
        if best < 30: continue
        # 별 쪽 길이: 긴 쪽(1) 짧은 쪽(0)
        side = []
        for a in np.unique(T.A2[Ws]):
            m = (T.A2 == a) & W & (T.Ln != 999); ls = T.Ln[m]; kl = T.Ln[m & Ws]
            if len(ls) > 1 and len(kl): side.append((kl.mean() - ls.min()) / max(1, ls.max() - ls.min()))
        out.append((best, round(frac, 2), round(float(np.mean(side)), 2) if side else -1, sx, sy))
out = [r for r in out if r[0] <= 70 and r[1] <= 0.35]; out.sort(key=lambda r: (-r[0], r[1]))
[print(r) for r in out[:30]]
