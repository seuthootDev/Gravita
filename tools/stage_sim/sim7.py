# Stage 7 탐색용 벡터 시뮬 (T13c 값: 추진 130, 상한 410, DT 1/60). 행성 + 공전 달 + 준비 단계(launch_frame).
# run(lay, L, A, B, ...) : L=출발 프레임, [A,B)=추진 프레임(절대) 배열. numpy로 여러 해법을 한 번에 돌린다.
# 결과 코드: 0 진행중/시간초과, 1 WIN, 2 PLANET, 3 MOON, 4 MAP_OUT. star: 별(반경 18+16) 지남 여부.
import numpy as np
DT = 1/60; TH = 130.0

def moon_pos(m, f):
    a = m['phase'] + m['w'] * f * DT
    return m['c'][0] + np.cos(a)*m['R'], m['c'][1] + np.sin(a)*m['R']

def gacc(sx, sy, px, py, s, r, md):
    dx = sx - px; dy = sy - py; raw = np.hypot(dx, dy)
    d = np.maximum(raw, md); k = np.where((raw > r) | (raw <= 1e-4), 0.0, s/(d*d)/np.maximum(raw, 1e-9))
    return dx*k, dy*k

def run(lay, L, A, B, grav=True, moon=True, maxf=2400, vmax=410.0, goal=None, star=None, trace=False):
    L = np.asarray(L); A = np.asarray(A); B = np.asarray(B); n = len(L)
    x = np.full(n, float(lay['ship'][0])); y = np.full(n, float(lay['ship'][1]))
    vx = np.zeros(n); vy = np.zeros(n); rot = np.full(n, np.arctan2(lay['v0'][1], lay['v0'][0]))
    fuel = np.full(n, lay['fuel']); res = np.zeros(n, int); fr = np.zeros(n, int); got = np.zeros(n, bool)
    launched = np.zeros(n, bool); goal = goal or lay.get('G'); star = star or lay.get('star')
    P = lay['planet']; M = lay['moon']; tr = []
    for f in range(maxf):
        act = res == 0
        if not act.any(): break
        newl = act & ~launched & (f >= L)
        vx[newl] = lay['v0'][0]; vy[newl] = lay['v0'][1]; launched |= newl
        live = act & launched
        mx, my = moon_pos(M, f)
        ax = np.zeros(n); ay = np.zeros(n)
        if grav:
            gx, gy = gacc(P['p'][0], P['p'][1], x, y, P['s'], P['r'], P['md']); ax += gx; ay += gy
            if moon:
                gx, gy = gacc(mx, my, x, y, M['s'], M['r'], M['md']); ax += gx; ay += gy
        on = live & (f >= A) & (f < B) & (fuel > 0)
        fuel = np.where(on, np.maximum(0, fuel - DT), fuel)
        ax = ax + np.where(on, np.cos(rot)*TH, 0); ay = ay + np.where(on, np.sin(rot)*TH, 0)
        nvx = vx + ax*DT; nvy = vy + ay*DT; sp = np.hypot(nvx, nvy)
        sc = np.where(sp > vmax, vmax/np.maximum(sp, 1e-9), 1.0); nvx *= sc; nvy *= sc
        nrot = np.where(nvx*nvx+nvy*nvy > 1, np.arctan2(nvy, nvx), rot)
        vx = np.where(live, nvx, vx); vy = np.where(live, nvy, vy); rot = np.where(live, nrot, rot)
        x = np.where(live, x+vx*DT, x); y = np.where(live, y+vy*DT, y)
        if trace: tr.append((x.copy(), y.copy()))
        # 충돌은 다음 프레임 위치의 달로 본다(엔진: 이동 후 Area 겹침, 다음 sim_tick 전) — 근사
        if star is not None:
            got |= live & (np.hypot(x-star[0], y-star[1]) < 34)
        c_pl = live & (np.hypot(x-P['p'][0], y-P['p'][1]) < P['b']+18)
        c_mo = live & moon & (np.hypot(x-mx, y-my) < 32)
        c_go = live & (goal is not None) & (np.hypot(x-goal[0], y-goal[1]) < 44) if goal is not None else np.zeros(n, bool)
        c_out = live & ~((x >= -160) & (x <= 1312) & (y >= -160) & (y <= 808))
        for code, c in ((2, c_pl), (3, c_mo), (1, c_go), (4, c_out)):
            hit = c & (res == 0); res[hit] = code; fr[hit] = f+1
    return res, fr, fuel, got, tr
