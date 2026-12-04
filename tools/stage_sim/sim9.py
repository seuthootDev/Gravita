# T17 Stage 9 시뮬 = sim8b + 표류 소행성(ast: p,v,period,phase, 반경 11, DriftObstacle과 같은 식, 출발 전에도 움직임). 원본 설명: T16 Stage 8 시뮬(numpy, 해법 여러 개를 한 번에). T15c 판정을 따른다:
#  위험 = 우주선 선체 캡슐(반지름 5, 길이 28, 중심 앞코 쪽 +1.5) vs 천체 그림 반경 × 0.85
#  Goal(26)·별(16) = 우주선 Reach 18
# 정지 천체만(블랙홀·행성). 출발은 frame L, 추진 [A,B) 두 구간까지. 결과 코드는 simb와 같다.
import numpy as np
DT = 1/60; TH = 130.0; REACH = 18.0; HULL_R = 5.0; HULL_HALF = 9.0; HULL_OFF = 1.5; HB = 0.85
PLANET = {0: (40, 200, 2.7e6, 60), 1: (50, 240, 6.75e6, 60), 2: (62, 280, 13.5e6, 60)}
BH = (24, 300, 18.0e6, 40)


def _g(sx, sy, px, py, s, r, md):
    dx = sx - px; dy = sy - py; raw = np.hypot(dx, dy)
    d = np.maximum(raw, md); k = np.where((raw > r) | (raw <= 1e-4), 0.0, s/(d*d)/np.maximum(raw, 1e-9))
    return dx*k, dy*k


def _seg_dist(x, y, rot, px, py):
    cx = np.cos(rot); cy = np.sin(rot)
    ox = x + cx*HULL_OFF; oy = y + cy*HULL_OFF
    t = np.clip((px-ox)*cx + (py-oy)*cy, -HULL_HALF, HULL_HALF)
    return np.hypot(px-(ox+cx*t), py-(oy+cy*t))


AST_R = 11.0
def ast_xy(a, f):
    if 'orbit' in a:  # DriftObstacle use_orbit: 중심 (cx,cy), 반경 R, orbit_speed w, phase_rad
        cx, cy, R, w, ph = a['orbit']; ang = ph + w*f*DT
        return cx + np.cos(ang)*R, cy + np.sin(ang)*R
    t = f*DT + a.get('phase', 0.0)
    if a.get('period', 0) > 0: t = t % a['period']
    return a['p'][0] + a['v'][0]*t, a['p'][1] + a['v'][1]*t


def bodies(lay):
    out = []  # (x, y, body, radius, strength, min_dist, code)
    for p in lay.get('planets', []):
        b, r, s, md = PLANET[p['cls']]; out.append((p['p'][0], p['p'][1], b, r, s, md, 2))
    for h in lay.get('bh', []):
        b, r, s, md = BH; out.append((h[0], h[1], b, r, s, md, 5))
    return out


def run(lay, A, B, L=0, A2=None, B2=None, grav=True, maxf=2400, trace=False):
    A = np.atleast_1d(np.asarray(A)); B = np.atleast_1d(np.asarray(B)); n = len(A)
    if A2 is None: A2 = np.zeros(n, int); B2 = np.zeros(n, int)
    vmax = lay.get('vmax', 410.0); BB = bodies(lay); goal = lay.get('G'); star = lay.get('star')
    wb = lay.get('wb', (0, 0, 1152, 648))
    x = np.full(n, float(lay['ship'][0])); y = np.full(n, float(lay['ship'][1]))
    vx = np.zeros(n); vy = np.zeros(n); rot = np.full(n, np.arctan2(lay['v0'][1], lay['v0'][0]))
    fuel = np.full(n, float(lay['fuel'])); res = np.zeros(n, int); fr = np.zeros(n, int)
    got = np.zeros(n, bool); peak = np.zeros(n); launched = False; tr = []
    for f in range(maxf):
        act = res == 0
        if not act.any(): break
        if f < L:
            continue
        if not launched:
            vx[:] = lay['v0'][0]; vy[:] = lay['v0'][1]; launched = True
        ax = np.zeros(n); ay = np.zeros(n)
        if grav:
            for (px, py, b, r, s, md, c) in BB:
                gx, gy = _g(px, py, x, y, s, r, md); ax += gx; ay += gy
        on = act & (((f >= A) & (f < B)) | ((f >= A2) & (f < B2))) & (fuel > 0)
        fuel = np.where(on, np.maximum(0, fuel - DT), fuel)
        ax = ax + np.where(on, np.cos(rot)*TH, 0); ay = ay + np.where(on, np.sin(rot)*TH, 0)
        nvx = vx + ax*DT; nvy = vy + ay*DT; sp = np.hypot(nvx, nvy)
        sc = np.where(sp > vmax, vmax/np.maximum(sp, 1e-9), 1.0); nvx *= sc; nvy *= sc
        nrot = np.where(nvx*nvx+nvy*nvy > 1, np.arctan2(nvy, nvx), rot)
        vx = np.where(act, nvx, vx); vy = np.where(act, nvy, vy); rot = np.where(act, nrot, rot)
        x = np.where(act, x+vx*DT, x); y = np.where(act, y+vy*DT, y)
        peak = np.where(act, np.maximum(peak, np.hypot(vx, vy)), peak)
        if trace: tr.append((x.copy(), y.copy(), vx.copy(), vy.copy()))
        if star is not None: got |= act & (np.hypot(x-star[0], y-star[1]) < 16+REACH)
        checks = [(c, _seg_dist(x, y, rot, px, py) < b*HB + HULL_R) for (px, py, b, r, s, md, c) in BB]
        for a in lay.get('ast', []):
            axy = ast_xy(a, f); checks.append((6, _seg_dist(x, y, rot, axy[0], axy[1]) < AST_R + HULL_R))
        if goal is not None: checks.append((1, np.hypot(x-goal[0], y-goal[1]) < 26+REACH))
        checks.append((4, ~((x >= wb[0]-160) & (x <= wb[0]+wb[2]+160) & (y >= wb[1]-160) & (y <= wb[1]+wb[3]+160))))
        for code, c in checks:
            hit = act & c & (res == 0); res[hit] = code; fr[hit] = f+1
    return dict(res=res, fr=fr, used=1-fuel/lay['fuel'], got=got, peak=peak, tr=tr)


def grid(lay, amax=400, step=2, lens=None, L=0, **kw):
    lens = lens if lens is not None else range(4, int(round(lay['fuel']*60))+1, step)
    AA, LL = np.meshgrid(np.arange(L, amax, step), np.array(list(lens)))
    A = AA.ravel(); B = A + LL.ravel()
    o = run(lay, A, B, L=L, **kw); o['A'] = A; o['B'] = B
    return o
