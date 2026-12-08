# T53 Stage 30 탐색(구간 1 = t50a 화염 수렴 배치 + 웜홀, 구간 2 = 출구 → 충전 정거장 → 자기장 행성 + Goal 12px 래스터).
#  구간 1: 상한까지 민 계획(A 0..120, N nsat..)이 화염을 같은 길로 돌아 나간다 → 그 길 위에 웜홀 입구 E, 출구 X(오른쪽 빈 곳 무작위).
#  구간 2: X에서 출구 속도 방향 직선 위에 정거장 C, 그 뒤 길 근처 자기장 행성 M(등급·회전 무작위).
#  계획 = A1 {0,40,80} × N1 {nsat, +6, +12} × (충전 프레임 + d, d 0..147 step 3, 남은 연료 끝까지 꾹).
#  칸 점수 = 9쌍 모두 d 연속 창 >= KWIN이면 WIN d 수 최소값. 나쁨 = 둘째 추진 없음 · 한 번 밀기 0.5% 초과 · 웜홀 끔 · 정거장 끔 ·
#  자기장 끔 · M 제거. 사용: python t53b.py <구간1 json> <seed> <초>
import sys, os, json, time, numpy as np, sim12 as S, t50s
GOODF = int(os.environ.get('GOODF', 1100))  # 좋은 칸은 출발 뒤 이 프레임 안에 닿아야(오래 도는 궤도 제외)
from t50s import ras, C, GX, GY
from t50r import hidden
WB = (0, 0, 1728, 756)


def nsat(lay):
    sp = np.hypot(*lay['v0']); return int(np.ceil((lay['vmax']-sp)/S.TH*60))


def seg1_path(seg):  # 기준 계획 (0, nsat)의 궤적, 화염 영향권을 나온 프레임
    ns = nsat(seg); o = S.run(seg, [0], [ns], maxf=1500, trace=True)
    X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
    VX = np.array([t[2][0] for t in o['tr']]); VY = np.array([t[3][0] for t in o['tr']])
    p = seg['planets'][0]; R = S.PLANET[p['cls']][1]; d = np.hypot(X-p['p'][0], Y-p['p'][1])
    e = o['fr'][0]-1 if o['fr'][0] > 0 else len(X); ins = np.nonzero(d[:e] < R)[0]
    return X[:e], Y[:e], VX[:e], VY[:e], (ins[-1]+1 if len(ins) else -1)


def gen(rng, seg, P):
    X, Y, VX, VY, k0 = P
    if k0 < 0 or len(X) < k0+30: return None
    k = int(rng.integers(k0+5, min(len(X), k0+120)))
    ex, ey = X[k], Y[k]
    if not (40 < ex < 1688 and 40 < ey < 716) or hidden(ex, ey): return None
    xx = rng.uniform(760, 1300); xy = rng.uniform(80, 676)
    if hidden(xx, xy) or np.hypot(xx-ex, xy-ey) < 300: return None
    B = seg['planets'][0]
    if np.hypot(xx-B['p'][0], xy-B['p'][1]) < S.PLANET[B['cls']][1] + 60: return None
    u = np.array([VX[k], VY[k]]); u /= np.hypot(*u)
    cd = rng.uniform(70, 260); cx, cy = xx+u[0]*cd, xy+u[1]*cd
    if not (60 < cx < 1668 and 60 < cy < 696) or hidden(cx, cy): return None
    cm = int(rng.choice([0, 1])); bm, Rm = S.PLANET[cm][:2]
    t = rng.uniform(60, 380); sg = rng.choice([-1, 1]); off = rng.uniform(bm+15, bm+S.MAG_MARGIN+30)
    px, py = cx+u[0]*t, cy+u[1]*t; mx = px - u[1]*sg*off; my = py + u[0]*sg*off
    if not (bm+40 < mx < 1728-bm-40 and bm+40 < my < 756-bm-40) or hidden(mx, my): return None
    if np.hypot(mx-B['p'][0], my-B['p'][1]) < S.PLANET[B['cls']][1] + Rm + 20: return None
    if np.hypot(mx-xx, my-xy) < Rm + 40 or np.hypot(mx-ex, my-ey) < Rm + 40: return None
    return dict(seg, worm=[dict(p=(round(ex), round(ey)), partner=1, off=(0, 0)), dict(p=(round(xx), round(xy)), partner=0, off=(0, 0))],
                charger=[(round(cx), round(cy))],
                planets=[B, dict(p=(round(mx), round(my)), cls=cm, ab='mag', spin=int(rng.choice([-1, 1])))])


def charge(lay, A, N, **kw):
    o = S.run(lay, A, A+N, maxf=1500, **kw); return o['charge_f'], o['warped']


def score(lay, top=3):
    F = int(round(lay['fuel']*60)); ns = nsat(lay)
    A = np.repeat([0, 40, 80], 3); N = np.minimum(np.tile([ns-6, ns-3, ns], 3), F)
    cf, wp = charge(lay, A, N)
    if not ((cf >= 0) & (wp == 1)).all(): return []
    cf1, wp1 = charge(lay, A, N, lag=1)
    if not ((cf1 >= 0) & (wp1 == 1)).all(): return []
    ds = np.arange(0, 150, 3); L2 = F  # 연료가 다하면 멈춘다
    R = np.array([(a, a+n, w+d, w+d+L2) for a, n, w in zip(A, N, cf) for d in ds])
    t50s.MAXF = GOODF; H = ras(lay, R[:, 0], R[:, 1], R[:, 2], R[:, 3], 3); t50s.MAXF = 1800; H = H.reshape(GY, GX, len(A), len(ds)).astype(np.int8)
    k = int(os.environ.get("KWIN", 8)); run = H[..., :len(ds)-k+1].copy()
    for j in range(1, k): run &= H[..., j:len(ds)-k+1+j]
    allok = run.any(3).all(2)
    B, M = lay['planets']; bm = S.PLANET[M['cls']][0]; bb = S.PLANET[B['cls']][0]
    ys, xs = np.mgrid[0:GY, 0:GX]*C
    ok = allok & (xs >= 60) & (xs <= 1668) & (ys >= 60) & (ys <= 696) & (np.hypot(xs-M['p'][0], ys-M['p'][1]) > bm+40) & (np.hypot(xs-B['p'][0], ys-B['p'][1]) > bb+100)
    for w in lay['worm']: ok &= np.hypot(xs-w['p'][0], ys-w['p'][1]) > 90
    if not ok.any(): return []
    ok &= ~np.vectorize(hidden)(xs, ys)
    Ab = np.repeat([0, 40, 80, 120], 8); Nb = np.tile(np.linspace(F//2, F, 8).astype(int), 4); z = np.zeros(len(Ab), int)
    bad = ras(lay, Ab, Ab+Nb, z, z, 4).any(2)  # 둘째 추진 없음(첫 추진 길이 여러 개)
    cb, _ = charge(lay, Ab, Nb); cb = np.where(cb >= 0, cb, 600)
    Rb = np.array([(a, a+n, w+d, w+d+L2) for a, n, w in zip(Ab, Nb, cb) for d in ds[::2]])
    if not (ok & ~bad).any(): return []
    bad |= ras(lay, Rb[:, 0], Rb[:, 1], Rb[:, 2], Rb[:, 3], 4, charger_on=False).any(2)  # 정거장 끔: 남긴 연료만
    Mn = {a: b for a, b in M.items() if a not in ('ab', 'spin')}
    for l, kw in ((lay, dict(worm_on=False)), (lay, dict(charger_on=False)), (dict(lay, planets=[B, Mn]), {}), (dict(lay, planets=[B]), {})):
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
    seg = json.loads(sys.argv[1]); seg = dict(seg, wb=tuple(seg['wb']), ship=tuple(seg['ship']), v0=tuple(seg['v0']))
    seg['planets'] = [dict(p, p=tuple(p['p'])) for p in seg['planets']]
    rng = np.random.default_rng(int(sys.argv[2])); secs = float(sys.argv[3]); t0 = time.time(); res = []; n = 0
    P = seg1_path(seg)
    while time.time()-t0 < secs:
        lay = gen(rng, seg, P)
        if lay is None: continue
        s = score(lay); n += 1
        if s: res.append((s[0][0], s, lay)); print('HIT', s, lay, flush=True)
    res.sort(key=lambda r: r[0], reverse=True)
    for r in res[:4]: print(r[0], r[1], r[2])
    print('n', n, 'time', round(time.time()-t0, 1))
