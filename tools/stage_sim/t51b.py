# T51 구간 2 탐색: t51lays 구간 1(출발 + P1 + 웜홀 입구 E) 고정, 웜홀 출구 X + 가스 구름(X를 덮음) + 행성 P2 무작위.
#  계획 = 웜홀 타는 (A1, N1) 쌍 × (출구 도착 + d, d 0..147 step 3, 남은 연료 끝까지 꾹). 칸(12px) 점수 = d 창 9프레임 이상인 쌍 수.
#  나쁨 = 한 번 밀기 2% 초과 · 웜홀 끔 · P1 제거 · P2 제거. 사용: python t51b.py <K 이름> <seed> <초>
import sys, time, numpy as np, sim12 as S
from t50s import ras, C, GX, GY
from t50r import hidden
from t51lays import *
MAXF = 1800


def pairs(lay):
    F = int(round(lay['fuel']*60))
    AA, NN = np.meshgrid(np.arange(0, 121, 15), np.arange(10, F-19, 8), indexing='ij'); A = AA.ravel(); N = NN.ravel()
    ws = []
    for lag in (0, 1):
        o = S.run(lay, A, A+N, maxf=900, trace=True, lag=lag)
        X = np.array([t[0] for t in o['tr']]); x0 = lay['worm'][1]['p'][0]
        w = np.abs(X - x0) < 1e-6; ws.append(np.where(w.any(0), np.argmax(w, 0), -1))
    ok = (ws[0] >= 0) & (ws[1] >= 0)
    return A[ok], N[ok], ws[0][ok], F


def gen(rng, k1):
    x = (round(rng.uniform(1000, 1600)), round(rng.uniform(120, 640)))
    lay = with_exit(k1, x)
    A, N, wf, F = pairs(lay)
    if len(A) < 12: return None
    o = S.run(lay, A[:1], A[:1]+N[:1], maxf=900, trace=True)
    k = wf[0]; vx, vy = o['tr'][k][2][0], o['tr'][k][3][0]; h = np.arctan2(vy, vx)
    cr = float(rng.choice([110, 130, 150])); co = rng.uniform(0.3, 0.7)*cr
    cl = (round(x[0]+np.cos(h)*co), round(x[1]+np.sin(h)*co))
    c2 = int(rng.choice([0, 1, 2])); b2, R2 = S.PLANET[c2][:2]
    dist = rng.uniform(320, 680); sg = rng.choice([-1, 1]); off = rng.uniform(0, R2*0.9)
    px = x[0]+np.cos(h)*dist - np.sin(h)*sg*off; py = x[1]+np.sin(h)*dist + np.cos(h)*sg*off
    if not (b2+40 < px < 1728-b2-40 and b2+40 < py < 756-b2-40): return None
    P1 = k1['planets'][0]; R1 = S.PLANET[P1['cls']][1]
    if np.hypot(px-P1['p'][0], py-P1['p'][1]) < R1+R2+10 or np.hypot(px-cl[0], py-cl[1]) < cr+b2+20: return None
    if np.hypot(px-k1['E'][0], py-k1['E'][1]) < R2+60 or np.hypot(cl[0]-k1['E'][0], cl[1]-k1['E'][1]) < cr+80: return None
    return dict(lay, planets=[P1, dict(p=(round(px), round(py)), cls=c2)], clouds=[dict(p=cl, r=cr)])


def score(lay, need=10, top=3, sfmax=0.02):
    A, N, wf, F = pairs(lay)
    if len(A) < 12: return []
    P2 = lay['planets'][1]; R2 = S.PLANET[P2['cls']][1]
    o = S.run(lay, A[:1], A[:1]+N[:1], maxf=900, trace=True); tr = o['tr']
    din = [k for k in range(wf[0], len(tr)) if np.hypot(tr[k][0][0]-P2['p'][0], tr[k][1][0]-P2['p'][1]) < R2]
    dmax = (din[0]-wf[0]) if din else 150
    if dmax < 24: return []
    ds = np.arange(0, min(dmax, 150), 3)  # 둘째 추진은 P2 영향권 밖 직선 구간에서 시작(근점 점화 아님)
    R = np.array([(a, a+n, w+d, w+d+F-n, d, i) for i, (a, n, w) in enumerate(zip(A, N, wf)) for d in ds])
    P1, P2 = lay['planets']; b2 = S.PLANET[P2['cls']][0]; cl = lay['clouds'][0]
    ys, xs = np.mgrid[0:GY, 0:GX]*C
    ok = (xs >= 960) & (xs <= 1668) & (ys >= 60) & (ys <= 696) & (np.hypot(xs-P2['p'][0], ys-P2['p'][1]) > b2+40)
    ok &= (np.hypot(xs-cl['p'][0], ys-cl['p'][1]) > cl['r']+30) & ~np.vectorize(hidden)(xs, ys)
    H = ras(lay, R[:, 0], R[:, 1], R[:, 2], R[:, 3], 3)
    npair = len(A); nd = len(ds)
    Hr = H.reshape(GY, GX, npair, nd).astype(np.int8)
    win3 = (Hr[..., :-3] & Hr[..., 1:-2] & Hr[..., 2:-1] & Hr[..., 3:]).any(3).sum(2)  # 12프레임 연속
    import os
    if os.environ.get('DBG'): print('dbg npair', npair, 'best', int((win3*ok).max()), flush=True)
    ok &= win3 >= need
    if not ok.any(): return []
    AA, NN = np.meshgrid(np.arange(0, 300, 4), np.arange(0, F+1, 3), indexing='ij'); z = np.zeros(AA.size, int)
    sf = ras(lay, AA.ravel(), AA.ravel()+NN.ravel(), z, z, 3).mean(2); bad = sf > sfmax
    a, b, a2, b2_ = R[:, 0], R[:, 1], R[:, 2], R[:, 3]
    for l, kw in ((lay, dict(worm_on=False)), (dict(lay, planets=[P2]), {}), (dict(lay, planets=[P1]), {})):
        if not (ok & ~bad).any(): return []
        bad |= ras(l, a, b, a2, b2_, 4, **kw).any(2)
    ok &= ~bad
    out = []
    for gy, gx in zip(*np.nonzero(ok)):
        out.append((int(win3[gy, gx]), npair, round(float(sf[gy, gx])*100, 1), int(gx*C), int(gy*C)))
    out.sort(reverse=True); return out[:top]


if __name__ == '__main__':
    k1 = eval(sys.argv[1]); rng = np.random.default_rng(int(sys.argv[2])); secs = float(sys.argv[3])
    t0 = time.time(); res = []; k = 0
    while time.time()-t0 < secs:
        lay = gen(rng, k1)
        if lay is None: continue
        s = score(lay); k += 1
        if s: res.append((s[0][0]/s[0][1], s, lay)); print('HIT', s, lay, flush=True)
    res.sort(key=lambda r: r[0], reverse=True)
    for r in res[:3]: print(round(r[0], 2), r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
