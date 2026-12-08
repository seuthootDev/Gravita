# T52 4판 구간 1(t51a 방식): 출발 → 상한 250까지 밀어 속도를 모음 → 얼음 행성 I 서리 영역을 지나며 느려짐(상태 수렴).
#  계획 = (A 0..120 step 10) × (N Ncap..F step 3, Ncap = 상한에 닿는 길이). 좋은 배치 = 방치 실패, 서리를 지나 살아 나가는 계획이 많고
#  서리 영역을 나온 프레임 + 30의 방향·속도 퍼짐이 작고, 서리 끔이면 그때 속도가 확실히 빠름(비율 < 0.8). 사용: python t52b.py <seed> <초>
import sys, time, numpy as np, sim12 as S
from t50r import hidden
WB = (0, 0, 1728, 756)


def gen(rng):
    sx = rng.uniform(100, 330); sy = rng.uniform(150, 610)
    if hidden(sx, sy): return None
    VMAX = float(rng.choice([300.0, 350.0])); sp = rng.uniform(190, VMAX-25); ang = rng.uniform(-0.7, 0.7)
    c = 0; b, R = S.PLANET[c][:2]
    dist = rng.uniform(330, 620); side = rng.choice([-1, 1]); off = rng.uniform(b+15, b+75)
    ux, uy = np.cos(ang), np.sin(ang); ix = sx + ux*dist - uy*side*off; iy = sy + uy*dist + ux*side*off
    if not (b+80 < ix < 900 and 200 < iy < 556): return None
    ncap = int(np.ceil((VMAX-sp)/S.TH*60)); fuel = round((ncap + int(rng.integers(20, 45)))/60, 2)
    return dict(ship=(round(sx), round(sy)), v0=(round(sp*ux), round(sp*uy)), vmax=VMAX, wb=WB, margin=160, fuel=fuel, ncap=ncap,
                planets=[dict(p=(round(ix), round(iy)), cls=c, ab='ice')])


def state(lay, A, N, k=30, **kw):  # 서리 영역 나온 프레임 fe, 그 뒤 k프레임의 (x, y, 방향, 속도)
    I = lay['planets'][0]; z = S.PLANET[I['cls']][0] + S.FROST_MARGIN
    o = S.run(lay, A, A+N, maxf=900, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); VX = np.array([t[2] for t in o['tr']]); VY = np.array([t[3] for t in o['tr']])
    T = len(X); end = np.where(o['fr'] > 0, o['fr']-1, T); alive = np.arange(T)[:, None] < end[None, :]
    ins = (np.hypot(X-I['p'][0], Y-I['p'][1]) < z) & alive; ent = np.maximum.accumulate(ins, 0); out = ent & ~ins & alive
    fe = np.where(out.any(0), np.argmax(out, 0), -1); j = np.clip(fe + k, 0, T-1); idx = np.arange(len(A))
    ok = (fe >= 0) & (j < end)
    return ok, fe, X[j, idx], Y[j, idx], np.arctan2(VY[j, idx], VX[j, idx]), np.hypot(VX[j, idx], VY[j, idx]), o


def score(lay):
    F = int(round(lay['fuel']*60)); nc = lay['ncap']
    z = np.zeros(1, int); o = S.run(lay, z, z, maxf=1500)
    if o['res'][0] in (0, 1): return None
    AA, NN = np.meshgrid(np.arange(0, 121, 10), np.arange(nc, F+1, 3), indexing='ij'); A = AA.ravel(); N = NN.ravel()
    ok, fe, x, y, h, sp, _ = state(lay, A, N)
    if ok.mean() < 0.6: return None
    I = lay['planets'][0]; RI = S.PLANET[I['cls']][1]
    okf, _, xf, yf, *_ = state(lay, A, N, k=150)  # 서리 뒤 2.5초: 붙잡히지 않고 영향권 밖으로 날아감
    ok &= okf & (np.hypot(xf-I['p'][0], yf-I['p'][1]) > RI + 10) & (xf > 150) & (xf < 1578) & (yf > 100) & (yf < 656)
    if ok.mean() < 0.6: return None
    ok2, _, _, _, h2, sp2, _ = state(lay, A, N, ability_on=False)
    hh = np.unwrap(h[ok]); spread = float(np.degrees(np.ptp(hh)))
    ratio = float(np.median(sp[ok]) / max(np.median(sp2[ok2]), 1)) if ok2.any() else 0.0
    return dict(frac=round(float(ok.mean()), 2), spread=round(spread, 1), sp=(int(sp[ok].min()), int(sp[ok].max())), ratio=round(ratio, 2),
                pos=(int(np.ptp(x[ok])), int(np.ptp(y[ok]))), fe=(int(fe[ok].min()), int(fe[ok].max())))


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; n = 0
    while time.time()-t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        s = score(lay); n += 1
        if s and s['ratio'] < 0.85 and s['spread'] < 30: res.append((s['spread'], s, lay))
    res.sort(key=lambda r: r[0])
    for r in res[:8]: print(r[1], r[2])
    print('n', n, len(res), 'time', round(time.time()-t0, 1))
