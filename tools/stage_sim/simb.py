# T15b 범용 벡터 시뮬: BodyClass 등급 표(scenes/core/BodyClass.gd와 같은 값) + 행성·위성·블랙홀·표류 소행성·웜홀.
# run(lay, L, A, B) : L=출발 프레임, [A,B)=추진 프레임(절대). 배열로 여러 해법을 한 번에 돌린다.
# 결과 코드: 0 시간초과, 1 WIN, 2 PLANET, 3 MOON, 4 MAP_OUT, 5 BLACK_HOLE, 6 HAZARD. got=별 지남.
# 근사(엔진과 1~2프레임 차이 가능) → 최종 값은 엔진 ReplayRunner로 확정한다.
import numpy as np
DT = 1/60; TH = 130.0; SHIP_R = 18.0
PLANET = {0: (40, 200, 2.7e6, 60), 1: (50, 240, 6.75e6, 60), 2: (62, 280, 13.5e6, 60)}  # body, radius, strength, min
MOON = {0: (10, 90, 0.4e6, 40), 1: (14, 110, 0.7e6, 40), 2: (18, 130, 1.1e6, 40)}
BH = (24, 300, 18.0e6, 40)

def _g(sx, sy, px, py, s, r, md):
    dx = sx - px; dy = sy - py; raw = np.hypot(dx, dy)
    d = np.maximum(raw, md); k = np.where((raw > r) | (raw <= 1e-4), 0.0, s/(d*d)/np.maximum(raw, 1e-9))
    return dx*k, dy*k

def moon_xy(m, planets, f):
    c = planets[m['c']]['p']; a = m['phase'] + m['w'] * f * DT
    return c[0] + np.cos(a)*m['R'], c[1] + np.sin(a)*m['R']

def ast_xy(a, f):
    t = f*DT + a['phase']
    if a.get('period', 0) > 0: t = t % a['period']
    return a['p'][0] + a['v'][0]*t, a['p'][1] + a['v'][1]*t

def run(lay, L, A, B, grav=True, maxf=2400, goal=None, star=None, trace=False, A2=None, B2=None):
    L = np.broadcast_to(np.asarray(L), np.shape(A)).astype(int); A = np.asarray(A); B = np.asarray(B); n = len(A)
    if A2 is None: A2 = np.zeros(n, int); B2 = np.zeros(n, int)
    vmax = lay.get('vmax', 410.0)
    x = np.full(n, float(lay['ship'][0])); y = np.full(n, float(lay['ship'][1]))
    vx = np.zeros(n); vy = np.zeros(n); rot = np.full(n, np.arctan2(lay['v0'][1], lay['v0'][0]))
    fuel = np.full(n, float(lay['fuel'])); res = np.zeros(n, int); fr = np.zeros(n, int); got = np.zeros(n, bool)
    launched = np.zeros(n, bool); goal = goal if goal is not None else lay.get('G'); star = star if star is not None else lay.get('star')
    P = lay.get('planets', []); M = lay.get('moons', []); H = lay.get('bh', []); AS = lay.get('ast', []); W = lay.get('worm', [])
    cool = np.zeros((len(W), n)); tr = []
    for f in range(maxf):
        act = res == 0
        if not act.any(): break
        newl = act & ~launched & (f >= L)
        vx[newl] = lay['v0'][0]; vy[newl] = lay['v0'][1]; launched |= newl
        live = act & launched
        mxy = [moon_xy(m, P, f) for m in M]
        ax = np.zeros(n); ay = np.zeros(n)
        if grav:
            for p in P:
                b, r, s, md = PLANET[p['cls']]; gx, gy = _g(p['p'][0], p['p'][1], x, y, s, r, md); ax += gx; ay += gy
            for m, (mx, my) in zip(M, mxy):
                b, r, s, md = MOON[m['cls']]; gx, gy = _g(mx, my, x, y, s, r, md); ax += gx; ay += gy
            for h in H:
                b, r, s, md = BH; gx, gy = _g(h[0], h[1], x, y, s, r, md); ax += gx; ay += gy
        on = live & (((f >= A) & (f < B)) | ((f >= A2) & (f < B2))) & (fuel > 0)
        fuel = np.where(on, np.maximum(0, fuel - DT), fuel)
        ax = ax + np.where(on, np.cos(rot)*TH, 0); ay = ay + np.where(on, np.sin(rot)*TH, 0)
        nvx = vx + ax*DT; nvy = vy + ay*DT; sp = np.hypot(nvx, nvy)
        sc = np.where(sp > vmax, vmax/np.maximum(sp, 1e-9), 1.0); nvx *= sc; nvy *= sc
        nrot = np.where(nvx*nvx+nvy*nvy > 1, np.arctan2(nvy, nvx), rot)
        vx = np.where(live, nvx, vx); vy = np.where(live, nvy, vy); rot = np.where(live, nrot, rot)
        x = np.where(live, x+vx*DT, x); y = np.where(live, y+vy*DT, y)
        cool = np.maximum(0, cool - DT)
        for i, w in enumerate(W):  # w = (pos, partner_index, arrival_offset)
            hit = live & (cool[i] <= 0) & (np.hypot(x-w[0][0], y-w[0][1]) < 22+SHIP_R)
            j = w[1]; pp = W[j][0]; off = W[i][2]
            x = np.where(hit, pp[0]+off[0], x); y = np.where(hit, pp[1]+off[1], y); cool[j] = np.where(hit, 1.3, cool[j])
        if trace: tr.append((x.copy(), y.copy()))
        if star is not None: got |= live & (np.hypot(x-star[0], y-star[1]) < 16+SHIP_R)
        checks = []
        for p in P: checks.append((2, np.hypot(x-p['p'][0], y-p['p'][1]) < PLANET[p['cls']][0]+SHIP_R))
        for m, (mx, my) in zip(M, mxy): checks.append((3, np.hypot(x-mx, y-my) < MOON[m['cls']][0]+SHIP_R))
        for h in H: checks.append((5, np.hypot(x-h[0], y-h[1]) < BH[0]+SHIP_R))
        for a in AS:
            axy = ast_xy(a, f); checks.append((6, np.hypot(x-axy[0], y-axy[1]) < 11+SHIP_R))
        if goal is not None: checks.append((1, np.hypot(x-goal[0], y-goal[1]) < 26+SHIP_R))
        checks.append((4, ~((x >= -160) & (x <= 1312) & (y >= -160) & (y <= 808))))
        for code, c in checks:
            hit = live & c & (res == 0); res[hit] = code; fr[hit] = f+1
    return res, fr, fuel, got, tr

def grid(lay, L=0, amax=None, step=2, lens=None, **kw):
    """한 번 추진 [A, A+len) 전 조합. 반환: A, B, res, fr, fuel_used_ratio, got"""
    amax = amax or L + 400; lens = lens or range(6, int(lay['fuel']*60)+1, step)
    AA, LL = np.meshgrid(np.arange(L, amax, step), np.array(list(lens)))
    A = AA.ravel(); B = A + LL.ravel()
    res, fr, fuel, got, _ = run(lay, L, A, B, **kw)
    return A, B, res, fr, 1 - fuel/lay['fuel'], got
