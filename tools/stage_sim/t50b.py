# T50 구간 2 탐색: t50a 배치(출발 + 화염 P1 + vmax) 고정, 반사판(P1 뒤 공통 길 위) + 자기장 행성 F(튕긴 길 옆) 무작위.
#  계획 = (A1 0..120 step 15) × (N1 Nsat..Nsat+30 step 10) × (튕김 + d, d 0..147 step 3, 남은 연료 끝까지 꾹).
#  칸 점수 = d 창 9프레임 이상인 (A1, N1) 쌍 수 (최대 27). 나쁨 = 한 번 밀기·자기장 끔(보통 행성)·반사판 끔·P1 제거·F 제거.
#  사용: python t50b.py <lay1 이름(t50lays)> <seed> <초>
import sys, time, numpy as np, sim12 as S
from t50s import ras, disc, C, GX, GY
from t50r import hidden
from t50lays import *
MAXF = 1800


def nsat(lay): return int(np.ceil((lay['vmax']-np.hypot(*lay['v0']))/S.TH*60))


def rep(lay, ns):
    o = S.run(lay, [40], [40+ns+10], maxf=MAXF, trace=True)
    X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
    VX = np.array([t[2][0] for t in o['tr']]); VY = np.array([t[3][0] for t in o['tr']])
    e = o['fr'][0]-1 if o['fr'][0] > 0 else len(X)
    return o, X[:e], Y[:e], VX[:e], VY[:e]


def gen(rng, lay1):
    ns = nsat(lay1); P1 = lay1['planets'][0]; b1, R1 = S.PLANET[P1['cls']][:2]
    _, X, Y, VX, VY = rep(dict(lay1, refl=[]), ns)
    d1 = np.hypot(X-P1['p'][0], Y-P1['p'][1])
    ins = np.nonzero(d1 < R1)[0]
    if len(ins) == 0: return None
    k0 = np.nonzero((np.arange(len(X)) > ins[-1]) & (d1 > R1+40))[0]
    k0 = k0[(X[k0] > 30) & (X[k0] < 1698) & (Y[k0] > 30) & (Y[k0] < 726)]
    if len(k0) < 5: return None
    k = int(rng.choice(k0[:400])); va = np.arctan2(VY[k], VX[k])
    L = float(rng.choice([140, 180])); ang = va + rng.choice([-1, 1])*rng.uniform(0.3, 1.25)
    lay = dict(lay1, refl=[dict(p=(round(X[k]), round(Y[k])), ang=round(float(ang), 2), len=L)])
    o, X, Y, VX, VY = rep(lay, ns); bf = int(o['bounce_f'][0])
    if bf < 0 or len(X) < bf+30 or bf < 120+int(round(lay1['fuel']*60))+40: return None
    c2 = int(rng.choice([0, 1])); b2, R2 = S.PLANET[c2][:2]
    j = int(rng.integers(bf+15, min(len(X), bf+260)))
    vv = np.array([VX[j], VY[j]]); vv /= np.hypot(*vv)+1e-9; sg = rng.choice([-1, 1])
    off = (b2+S.MAG_MARGIN)*rng.uniform(0.4, 1.6)
    fx = X[j]-vv[1]*sg*off; fy = Y[j]+vv[0]*sg*off
    if not (b2+40 < fx < 1728-b2-40 and b2+40 < fy < 756-b2-40): return None
    if np.hypot(fx-P1['p'][0], fy-P1['p'][1]) < R1+R2+10: return None
    rp = lay['refl'][0]['p']
    if np.hypot(fx-rp[0], fy-rp[1]) < b2+S.MAG_MARGIN+L/2: return None
    return dict(lay, planets=[P1, dict(p=(round(fx), round(fy)), cls=c2, ab='mag', spin=int(rng.choice([1, -1])))])


def plans(lay):
    ns = nsat(lay); F = int(round(lay['fuel']*60))
    AA, NN = np.meshgrid(np.arange(0, 121, 15), np.arange(ns, ns+31, 10), indexing='ij'); A = AA.ravel(); N = NN.ravel()
    bf = S.run(lay, A, A+N, maxf=MAXF)['bounce_f']
    if (bf < 0).any(): return None
    ds = np.arange(0, 150, 3)
    return np.array([(a, a+n, b+d, b+d+F-n, d, i) for i, (a, n, b) in enumerate(zip(A, N, bf)) for d in ds])


def score(lay, need=14, top=3):
    R = plans(lay)
    if R is None: return []
    F = int(round(lay['fuel']*60)); P1, Fp = lay['planets']; bF = S.PLANET[Fp['cls']][0]
    ys, xs = np.mgrid[0:GY, 0:GX]*C
    ok = (xs >= 60) & (xs <= 1668) & (ys >= 60) & (ys <= 696) & (np.hypot(xs-Fp['p'][0], ys-Fp['p'][1]) > bF+40)
    ok &= (np.hypot(xs-P1['p'][0], ys-P1['p'][1]) > S.PLANET[P1['cls']][1]) & ~np.vectorize(hidden)(xs, ys)
    a, b, a2, b2 = R[:, 0], R[:, 1], R[:, 2], R[:, 3]
    H = ras(lay, a, b, a2, b2, 3)
    npair = R[:, 5].max()+1; nd = 50
    Hr = H.reshape(GY, GX, npair, nd).astype(np.int8)
    # 연속 3칸(9프레임) 창이 있는 쌍
    win3 = (Hr[..., :-2] & Hr[..., 1:-1] & Hr[..., 2:]).any(3).sum(2)
    ok &= win3 >= need
    if not ok.any(): return []
    AA, NN = np.meshgrid(np.arange(0, 300, 4), np.arange(0, F+1, 3), indexing='ij'); z = np.zeros(AA.size, int)
    sf = ras(lay, AA.ravel(), AA.ravel()+NN.ravel(), z, z, 3).mean(2); bad = sf > 0.02
    Fq = {k: v for k, v in Fp.items() if k not in ('ab', 'spin')}
    for l, kw in ((dict(lay, planets=[P1, Fq]), {}), (lay, dict(refl_on=False)), (dict(lay, planets=[Fp]), {}), (dict(lay, planets=[P1]), {})):
        if not (ok & ~bad).any(): return []
        bad |= ras(l, a, b, a2, b2, 4, **kw).any(2)
    ok &= ~bad
    out = []
    for gy, gx in zip(*np.nonzero(ok)):
        w = Hr[gy, gx]; dr = [int(np.ptp(np.nonzero(r)[0])*3) if r.any() else 0 for r in w]
        out.append((int(win3[gy, gx]), int(np.median(dr)), round(float(sf[gy, gx])*100, 1), int(gx*C), int(gy*C)))
    out.sort(reverse=True); return out[:top]


if __name__ == '__main__':
    lay1 = dict(eval(sys.argv[1])); rng = np.random.default_rng(int(sys.argv[2])); secs = float(sys.argv[3])
    t0 = time.time(); res = []; k = 0
    while time.time()-t0 < secs:
        lay = gen(rng, lay1)
        if lay is None: continue
        s = score(lay); k += 1
        if s: res.append((s[0], s, lay)); print('HIT', s, lay, flush=True)
    res.sort(key=lambda r: r[0], reverse=True)
    for r in res[:3]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
