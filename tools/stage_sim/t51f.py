# T51 구간 2 탐색 4판(t51f): 3판 + P2 = 얼음 행성, 모인 출구 길이 서리 영역(몸체+60)을 스치게 놓는다. 나쁨에 '서리 끔' 추가.
# (3판 설명) K3 구간 1은 N1 >= 57이면 상한 250에 닿아 같은 길(시간만 밀림) → 웜홀 출구 상태가 하나로 모인다.
#  출구 X + 행성 P2(출구 근처, 우주선을 느리게 하고 휘게) 무작위. 계획 = A1 {0, 40, 80} × N1 {58, 66, 74} × (출구 + d, d 0..150 step 3, 남은 연료 끝까지 꾹).
#  칸 점수 = 9쌍 모두 d 연속 창 >= 24프레임이면 창 길이 최소값. 나쁨 = 둘째 추진 없음 · 한 번 밀기 0.5% 초과 · P1 제거 · P2 제거 · 웜홀 끔.
#  사용: python t51e.py <seed> <초>
import sys, time, numpy as np, sim12 as S
from t50s import ras, C, GX, GY
from t50r import hidden
from t51lays import K3, with_exit
MAXF = 1800


H0 = 0.117


def gen(rng):
    x = (round(rng.uniform(980, 1380)), round(rng.uniform(100, 660)))
    c2 = int(rng.choice([0, 1, 2])); b2, R2 = S.PLANET[c2][:2]
    t = rng.uniform(120, 420); off = rng.choice([-1, 1])*rng.uniform(b2+20, b2+S.FROST_MARGIN+10)
    px = x[0]+np.cos(H0)*t - np.sin(H0)*off; py = x[1]+np.sin(H0)*t + np.cos(H0)*off
    if not (b2+40 < px < 1728-b2-40 and b2+40 < py < 756-b2-40): return None
    lay = with_exit(K3, x); P1 = K3['planets'][0]
    if np.hypot(px-P1['p'][0], py-P1['p'][1]) < 200+R2+10 or np.hypot(px-K3['E'][0], py-K3['E'][1]) < R2+60: return None
    return dict(lay, planets=[P1, dict(p=(round(px), round(py)), cls=c2, ab='ice')])


def warpf(lay, A, B):
    o = S.run(lay, A, B, maxf=700, trace=True); X = np.array([t[0] for t in o['tr']])
    w = np.abs(X - lay['worm'][1]['p'][0]) < 1e-6; return np.where(w.any(0), np.argmax(w, 0), -1)


def score(lay, top=3):
    F = int(round(lay['fuel']*60))
    A = np.repeat([0, 40, 80], 3); N = np.tile([58, 66, 74], 3)
    wf = warpf(lay, A, A+N)
    if (wf < 0).any(): return []
    ds = np.arange(0, 150, 3)
    R = np.array([(a, a+n, w+d, w+d+F-n) for a, n, w in zip(A, N, wf) for d in ds])
    H = ras(lay, R[:, 0], R[:, 1], R[:, 2], R[:, 3], 3).reshape(GY, GX, len(A), len(ds)).astype(np.int8)
    k = 8; run = H[..., :len(ds)-k+1].copy()
    for j in range(1, k): run &= H[..., j:len(ds)-k+1+j]
    allok = run.any(3).all(2)
    P1, P2 = lay['planets']; b2 = S.PLANET[P2['cls']][0]
    ys, xs = np.mgrid[0:GY, 0:GX]*C
    ok = allok & (xs >= 940) & (xs <= 1668) & (ys >= 60) & (ys <= 696) & (np.hypot(xs-P2['p'][0], ys-P2['p'][1]) > b2+40)
    if not ok.any(): return []
    ok &= ~np.vectorize(hidden)(xs, ys)
    z = np.zeros(len(A), int)
    bad = ras(lay, A, A+N, z, z, 4).any(2)
    P2q = dict(p=P2['p'], cls=P2['cls'])
    for l, kw in ((lay, dict(worm_on=False)), (dict(lay, planets=[P2]), {}), (dict(lay, planets=[P1]), {}), (dict(lay, planets=[P1, P2q]), {})):
        if not (ok & ~bad).any(): return []
        bad |= ras(l, R[:, 0], R[:, 1], R[:, 2], R[:, 3], 4, **kw).any(2)
    ok &= ~bad
    if not ok.any(): return []
    AA, NN = np.meshgrid(np.arange(0, 300, 4), np.arange(0, F+1, 3), indexing='ij'); z = np.zeros(AA.size, int)
    sf = ras(lay, AA.ravel(), AA.ravel()+NN.ravel(), z, z, 3).mean(2); ok &= sf <= 0.005
    cnt = H.sum(3).min(2)
    out = [(int(cnt[gy, gx])*3, round(float(sf[gy, gx])*100, 2), int(gx*C), int(gy*C)) for gy, gx in zip(*np.nonzero(ok))]
    out.sort(reverse=True); return out[:top]


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; n = 0
    while time.time()-t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        s = score(lay); n += 1
        if s: res.append((s[0][0], s, lay)); print('HIT', s, lay, flush=True)
    res.sort(key=lambda r: r[0], reverse=True)
    for r in res[:4]: print(r[0], r[1], r[2])
    print('n', n, 'time', round(time.time()-t0, 1))
