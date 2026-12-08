# T63(나) 웜홀 탐색: 스침 뒤 모이는 곳(E)에 웜홀 입구 → 출구 X → 가까운 Goal. 반사판·정거장은 실패(길이 요정으로 감).
# python t63nw.py ex,ey x0,x1,st y0,y1,st
import sys, json, time, numpy as np, sim14 as S, t63n as T
from sim9 import HB, HULL_R, REACH
from sim10 import WH_R
import os
ST = tuple(map(int, os.environ.get('ST', '844,168').split(','))); SR = 40 * HB + HULL_R; GR = 26 + REACH
X, Y, al, o = T.traces(); F = np.arange(len(X))[:, None]
ts0 = T.first_hit(X, Y, al, ST, SR)
def ok_pt(p, rad):
    x, y = p
    return not T.bad_zone(p) and np.hypot(x - 697, y - 317) > 100 + rad + 20 and np.hypot(x - 258, y - 255) > 62 + rad + 20 \
        and np.hypot(x - ST[0], y - ST[1]) > 40 + rad + 20
GG = np.array([(gx, gy) for gx in range(48, 1110, 24) for gy in range(48, 600, 24) if ok_pt((gx, gy), 26)])
# 반사판 없이(웜홀 없음) 칸마다 닿는 입력 수
def grid_first(nx, ny, valid, kk=None):
    G = GG if kk is None else GG[kk]
    first = np.full((len(G), nx.shape[1]), 10**6)
    for f in range(0, nx.shape[0], 2):
        v = valid[f]
        if not v.any(): continue
        d = (np.hypot(G[:, 0:1] - nx[f][None, :], G[:, 1:2] - ny[f][None, :]) < GR) & v[None, :]
        first = np.where(d & (first == 10**6), f, first)
    return first
def wsim(l, idx, lag=0, **kw):
    ob = S.run(l, np.zeros(len(idx), int), np.full(len(idx), T.B1), A2=T.A2[idx], B2=T.A2[idx] + T.Ln[idx], maxf=T.MAXF, trace=True, lag=lag, **kw)
    nx = np.array([t[0] for t in ob['tr']]); ny = np.array([t[1] for t in ob['tr']]); Fn = np.arange(len(nx))[:, None]
    dead = np.where(ob['res'] == 0, 10**6, ob['fr'] - 1); alv = Fn < dead[None, :]
    ts = T.first_hit(nx, ny, alv, ST, SR)
    return nx, ny, alv & (Fn < ts[None, :]), ob
if __name__ == '__main__':
    E = tuple(map(int, sys.argv[1].split(','))); r0 = [int(v) for v in sys.argv[2].split(',')]; r1 = [int(v) for v in sys.argv[3].split(',')]
    nbf = grid_first(X, Y, al & (F < ts0[None, :])); NB = (nbf < 10**6).sum(1)
    ef = T.first_hit(X, Y, al & (F < ts0[None, :]), E, WH_R + REACH); idx = np.where(ef < 10**6)[0]
    print('entrance inputs', len(idx), flush=True)
    out = []; t0 = time.time()
    for xx in range(r0[0], r0[1] + 1, r0[2]):
        for xy in range(r1[0], r1[1] + 1, r1[2]):
            if not ok_pt((xx, xy), 22) or np.hypot(xx - E[0], xy - E[1]) < 200: continue
            l = json.loads(json.dumps(T.BASE)); l['worm'] = [dict(p=E, partner=1, off=(0, 0)), dict(p=(xx, xy), partner=0, off=(0, 0))]
            near = np.where(np.hypot(GG[:, 0] - xx, GG[:, 1] - xy) < 260)[0]
            nx, ny, val, ob = wsim(l, idx)
            wf = np.where(ob['warped'] > 0, ef[idx], 10**6)
            first = grid_first(nx, ny, val & (np.arange(len(nx))[:, None] > wf[None, :]), near)
            a2 = T.A2[idx]; ln = T.Ln[idx]
            for j, k in enumerate(near):
                W = first[j] < 10**6
                if W.sum() < 80 or NB[k] > W.sum() * 0.05 or (W & (ln == 999)).any(): continue
                good = np.array([W[(a2 == a) & (ln != 999)].sum() >= 3 for a in T.A2S])
                best = max([(e - s + 1) * 2 for s, e in T.runs(good)], default=0)
                if best < 60: continue
                out.append((best, int(W.sum()), int(NB[k]), xx, xy, int(GG[k, 0]), int(GG[k, 1]), int(np.median(first[j][W]))))
        print('col', xx, round(time.time() - t0), len(out), flush=True)
    out.sort(key=lambda r: (-r[0], -r[1]))
    [print(r) for r in out[:30]]
    json.dump(out, open(f't63nw_{sys.argv[2]}.json', 'w'))
