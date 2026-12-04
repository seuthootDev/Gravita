# T17 Stage 9(두 달 맞추기) 시뮬. numpy로 해법 수천 개를 한 번에 돈다.
# = sim8b(T15c 판정: 선체 캡슐 vs 그림×0.85, Goal 26·별 16 + Reach 18) + 공전 달(등급 표 MOON) + 해법마다 다른 출발 프레임 L.
# lay = {ship, v0, fuel, planets:[{p,cls}], moons:[{c:행성 번호, cls, R, w, ph}], G?, star?}
# run(lay, L, A, B, moon_on=[True,...], raster=True) → res(0 진행/시간초과,1 WIN,2 PLANET,3 MOON,4 MAP_OUT), Goal 래스터 H[n,gx,gy]
import numpy as np
DT = 1/60; TH = 130.0; REACH = 18.0; HULL_R = 5.0; HULL_HALF = 9.0; HULL_OFF = 1.5; HB = 0.85
PLANET = {0: (40, 200, 2.7e6, 60), 1: (50, 240, 6.75e6, 60), 2: (62, 280, 13.5e6, 60)}
MOON = {0: (10, 90, 4.0e5, 40), 1: (14, 110, 7.0e5, 40), 2: (18, 130, 1.1e6, 40)}
GS = 20; GX = np.arange(40, 1120, GS); GY = np.arange(40, 620, GS)


def _g(sx, sy, px, py, s, r, md):
    dx = sx - px; dy = sy - py; raw = np.hypot(dx, dy)
    d = np.maximum(raw, md); k = np.where((raw > r) | (raw <= 1e-4), 0.0, s/(d*d)/np.maximum(raw, 1e-9))
    return dx*k, dy*k


def _seg(x, y, rot, px, py):
    cx = np.cos(rot); cy = np.sin(rot); ox = x + cx*HULL_OFF; oy = y + cy*HULL_OFF
    t = np.clip((px-ox)*cx + (py-oy)*cy, -HULL_HALF, HULL_HALF)
    return np.hypot(px-(ox+cx*t), py-(oy+cy*t))


def moon_xy(lay, m, f):
    c = lay['planets'][m['c']]['p']; a = m['ph'] + m['w']*f*DT
    return c[0] + np.cos(a)*m['R'], c[1] + np.sin(a)*m['R']


def run(lay, L, A, B, moon_on=None, maxf=1800, raster=False, trace=False):
    L = np.atleast_1d(np.asarray(L)); A = np.atleast_1d(np.asarray(A)); B = np.atleast_1d(np.asarray(B)); n = len(L)
    moons = [m for i, m in enumerate(lay.get('moons', [])) if moon_on is None or moon_on[i]]
    goal = lay.get('G'); star = lay.get('star'); vmax = lay.get('vmax', 410.0)
    x = np.full(n, float(lay['ship'][0])); y = np.full(n, float(lay['ship'][1]))
    vx = np.zeros(n); vy = np.zeros(n); rot = np.full(n, np.arctan2(lay['v0'][1], lay['v0'][0]))
    fuel = np.full(n, float(lay['fuel'])); res = np.zeros(n, int); fr = np.zeros(n, int)
    got = np.zeros(n, bool); launched = np.zeros(n, bool); tr = []
    H = np.zeros((n, len(GX), len(GY)), bool) if raster else None
    for f in range(maxf):
        act = res == 0
        if not act.any(): break
        newl = act & ~launched & (f >= L)
        vx[newl] = lay['v0'][0]; vy[newl] = lay['v0'][1]; launched |= newl
        live = act & launched
        if not live.any(): continue
        ax = np.zeros(n); ay = np.zeros(n); MP = []
        for p in lay['planets']:
            b, r, s, md = PLANET[p['cls']]; gx, gy = _g(p['p'][0], p['p'][1], x, y, s, r, md); ax += gx; ay += gy
        for m in moons:
            mx, my = moon_xy(lay, m, f); MP.append((mx, my, MOON[m['cls']][0]))
            b, r, s, md = MOON[m['cls']]; gx, gy = _g(mx, my, x, y, s, r, md); ax += gx; ay += gy
        on = live & (f >= A) & (f < B) & (fuel > 0)
        fuel = np.where(on, np.maximum(0, fuel - DT), fuel)
        ax = ax + np.where(on, np.cos(rot)*TH, 0); ay = ay + np.where(on, np.sin(rot)*TH, 0)
        nvx = vx + ax*DT; nvy = vy + ay*DT; sp = np.hypot(nvx, nvy)
        sc = np.where(sp > vmax, vmax/np.maximum(sp, 1e-9), 1.0); nvx *= sc; nvy *= sc
        nrot = np.where(nvx*nvx+nvy*nvy > 1, np.arctan2(nvy, nvx), rot)
        vx = np.where(live, nvx, vx); vy = np.where(live, nvy, vy); rot = np.where(live, nrot, rot)
        x = np.where(live, x+vx*DT, x); y = np.where(live, y+vy*DT, y)
        if trace: tr.append((x.copy(), y.copy()))
        if star is not None: got |= live & (np.hypot(x-star[0], y-star[1]) < 16+REACH)
        checks = []
        for p in lay['planets']:
            checks.append((2, _seg(x, y, rot, p['p'][0], p['p'][1]) < PLANET[p['cls']][0]*HB + HULL_R))
        for (mx, my, b) in MP:
            checks.append((3, _seg(x, y, rot, mx, my) < b*HB + HULL_R))
        if goal is not None: checks.append((1, np.hypot(x-goal[0], y-goal[1]) < 26+REACH))
        checks.append((4, ~((x >= -160) & (x <= 1312) & (y >= -160) & (y <= 808))))
        for code, c in checks:
            hit = live & c & (res == 0); res[hit] = code; fr[hit] = f+1
        if raster and f % 2 == 0:
            idx = np.nonzero(live & (res == 0) & (x > -40) & (x < 1190) & (y > -40) & (y < 690))[0]
            if len(idx):
                px = x[idx]; py = y[idx]; ix = np.round((px-40)/GS).astype(int); iy = np.round((py-40)/GS).astype(int)
                for dx in range(-2, 3):
                    for dy in range(-2, 3):
                        jx = ix+dx; jy = iy+dy; ok = (jx >= 0) & (jx < len(GX)) & (jy >= 0) & (jy < len(GY))
                        ok &= np.hypot(px-GX[np.clip(jx, 0, len(GX)-1)], py-GY[np.clip(jy, 0, len(GY)-1)]) < 26+REACH
                        H[idx[ok], jx[ok], jy[ok]] = True
    return dict(res=res, fr=fr, used=1-fuel/lay['fuel'], got=got, H=H, tr=tr)
