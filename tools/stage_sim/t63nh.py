# T63(나) 충전 정거장 탐색: 스침 뒤 모이는 길목에 정거장 → 받은 뒤 d프레임 기다렸다 끝까지 꾹(A3) → Goal.
# 정거장이 없으면(같은 입력) Goal에 못 닿아야 한다. python t63nh.py cx0,cx1,st cy0,cy1,st
import sys, json, time, numpy as np, sim14 as S, t63n as T
from sim9 import HB, HULL_R, REACH
from sim12 import CH_R
ST = (844, 168); SR = 40 * HB + HULL_R; GR = 26 + REACH
X, Y, al, o = T.traces(); F = np.arange(len(X))[:, None]
ts0 = T.first_hit(X, Y, al, ST, SR)
GG = np.array([(gx, gy) for gx in range(64, 1100, 24) for gy in range(48, 600, 24) if not T.bad_zone((gx, gy))
               and np.hypot(gx - 697, gy - 317) > 150 and np.hypot(gx - 258, gy - 255) > 110])
DS = [0, 15, 30, 45]
def grid_first(nx, ny, valid):
    first = np.full((len(GG), nx.shape[1]), 10**6)
    for f in range(0, nx.shape[0], 2):
        v = valid[f]
        if not v.any(): continue
        d = (np.hypot(GG[:, 0:1] - nx[f][None, :], GG[:, 1:2] - ny[f][None, :]) < GR) & v[None, :]
        first = np.where(d & (first == 10**6), f, first)
    return first
def sim(l, idx, a3, **kw):
    ob = S.run(l, np.zeros(len(idx), int), np.full(len(idx), T.B1), A2=T.A2[idx], B2=T.A2[idx] + T.Ln[idx], A3=a3, B3=a3 + 999, maxf=T.MAXF, trace=True, **kw)
    nx = np.array([t[0] for t in ob['tr']]); ny = np.array([t[1] for t in ob['tr']]); Fn = np.arange(len(nx))[:, None]
    dead = np.where(ob['res'] == 0, 10**6, ob['fr'] - 1); alv = Fn < dead[None, :]
    ts = T.first_hit(nx, ny, alv, ST, SR)
    return nx, ny, alv & (Fn < ts[None, :]), ob
if __name__ == '__main__':
    r0 = [int(v) for v in sys.argv[1].split(',')]; r1 = [int(v) for v in sys.argv[2].split(',')]
    out = []; t0 = time.time()
    for cx in range(r0[0], r0[1] + 1, r0[2]):
        for cy in range(r1[0], r1[1] + 1, r1[2]):
            if np.hypot(cx - 697, cy - 317) < 100 + 40 or np.hypot(cx - ST[0], cy - ST[1]) < 40 + 40: continue
            cf = T.first_hit(X, Y, al & (F < ts0[None, :]), (cx, cy), CH_R + REACH)
            idx = np.where(cf < 10**6)[0]
            if len(idx) < 120: continue
            l = json.loads(json.dumps(T.BASE)); l['charger'] = [(cx, cy)]
            for d in DS:
                a3 = cf[idx] + d
                nx, ny, val, ob = sim(l, idx, a3)
                first = grid_first(nx, ny, val & (np.arange(len(nx))[:, None] > a3[None, :]))
                mx, my, mval, _ = sim(l, idx, a3, charger_on=False)
                nfirst = grid_first(mx, my, mval & (np.arange(len(mx))[:, None] > a3[None, :]))
                a2 = T.A2[idx]; ln = T.Ln[idx]
                for k in np.where((first < 10**6).sum(1) >= 60)[0]:
                    W = first[k] < 10**6; nb = int((nfirst[k] < 10**6).sum())
                    if nb > W.sum() * 0.05 or (W & (ln == 999)).any(): continue
                    good = np.array([W[(a2 == a) & (ln != 999)].sum() >= 3 for a in T.A2S])
                    best = max([(e - s + 1) * 2 for s, e in T.runs(good)], default=0)
                    if best < 40: continue
                    out.append((best, int(W.sum()), nb, cx, cy, d, int(GG[k, 0]), int(GG[k, 1]), int(np.median(first[k][W]))))
            print('col', cx, cy, len(idx), round(time.time() - t0), len(out), flush=True)
    out.sort(key=lambda r: (-r[0], -r[1]))
    [print(r) for r in out[:30]]
    json.dump(out, open(f't63nh_{sys.argv[1]}_{sys.argv[2]}.json', 'w'))
