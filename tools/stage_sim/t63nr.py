# T63(나) 반사판 탐색: 34 길(스침 뒤 왼쪽 위로 모이는 곳) 앞에 반사판을 두고, 튕긴 *뒤에* 닿는 Goal 자리를 찾는다.
# 폭풍 ST 고정. 반사판 근처를 지나는 입력만 다시 돌린다. Goal은 반사판 없이 닿는 입력 nb가 적어야 한다.
# python t63nr.py cx0,cx1,step cy0,cy1,step ang0,ang1,step len
import sys, json, time, numpy as np, sim14 as S, t63n as T
from sim9 import HB, HULL_R, REACH
ST = (844, 168); SR = 40 * HB + HULL_R; GR = 26 + REACH
X, Y, al, o = T.traces()
ts0 = T.first_hit(X, Y, al, ST, SR)
GX = np.arange(64, 1100, 24); GY = np.arange(48, 600, 24)
GG = np.array([(gx, gy) for gx in GX for gy in GY if not T.bad_zone((gx, gy)) and np.hypot(gx - 697, gy - 317) > 150 and np.hypot(gx - 258, gy - 255) > 110])
# 반사판 없이 Goal 칸에 닿는 입력 수(폭풍 전)
def hits_grid(Xs, Ys, valid):  # Xs,Ys: (F, n), valid (F, n) → 칸마다 처음 닿는 프레임 (G, n)
    first = np.full((len(GG), Xs.shape[1]), 10**6)
    for f in range(0, Xs.shape[0], 2):
        v = valid[f]
        if not v.any(): continue
        d = np.hypot(GG[:, 0:1] - Xs[f][None, :], GG[:, 1:2] - Ys[f][None, :]) < GR
        d &= v[None, :]; first = np.where(d & (first == 10**6), f, first)
    return first
F = np.arange(len(X))[:, None]
nb_first = hits_grid(X, Y, al & (F < ts0[None, :]))
NB = (nb_first < 10**6).sum(1)
r0 = [int(v) for v in sys.argv[1].split(',')]; r1 = [int(v) for v in sys.argv[2].split(',')]; ra = [int(v) for v in sys.argv[3].split(',')]
RL = float(sys.argv[4]); out = []; t0 = time.time()
for cx in range(r0[0], r0[1] + 1, r0[2]):
    for cy in range(r1[0], r1[1] + 1, r1[2]):
        near = ((np.hypot(X - cx, Y - cy) < RL / 2 + 25) & al & (F < ts0[None, :])).any(0)
        idx = np.where(near)[0]
        if len(idx) < 150: continue
        for ad in range(ra[0], ra[1] + 1, ra[2]):
            l = json.loads(json.dumps(T.BASE)); l['refl'] = [dict(p=(cx, cy), ang=np.radians(ad), len=RL)]
            ob = S.run(l, np.zeros(len(idx), int), np.full(len(idx), T.B1), A2=T.A2[idx], B2=T.A2[idx] + T.Ln[idx], maxf=T.MAXF, trace=True)
            nx = np.array([t[0] for t in ob['tr']]); ny = np.array([t[1] for t in ob['tr']]); Fn = np.arange(len(nx))[:, None]
            dead = np.where(ob['res'] == 0, 10**6, ob['fr'] - 1)
            ts = T.first_hit(nx, ny, Fn < dead[None, :], ST, SR)
            bf = np.where(ob['bounces'] > 0, ob['bounce_f'], 10**6)
            valid = (Fn < dead[None, :]) & (Fn < ts[None, :]) & (Fn > bf[None, :])
            first = hits_grid(nx, ny, valid); Wg = first < 10**6
            a2 = T.A2[idx]; ln = T.Ln[idx]
            for k in np.where(Wg.sum(1) >= 120)[0]:
                if NB[k] > 3 or np.hypot(GG[k, 0] - cx, GG[k, 1] - cy) < RL / 2 + 30: continue
                W = Wg[k]
                if (W & (ln == 999)).any(): continue
                good = np.array([W[(a2 == a) & (ln != 999)].sum() >= 3 for a in T.A2S])
                best = max([(e - s + 1) * 2 for s, e in T.runs(good)], default=0)
                if best < 60: continue
                out.append((best, int(W.sum()), int(NB[k]), cx, cy, ad, int(GG[k, 0]), int(GG[k, 1]), int(np.median(first[k][W]))))
    print('col', cx, cy, round(time.time() - t0), len(out), flush=True)
out.sort(key=lambda r: (-r[0], -r[1]))
[print(r) for r in out[:30]]
json.dump(out, open(f't63nr_{sys.argv[1]}_{sys.argv[2]}.json', 'w'))
