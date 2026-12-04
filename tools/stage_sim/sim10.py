# T18 Stage 10 시뮬 = sim9 + 웜홀(simb·sim5 방식). worm = [dict(p=(x,y), partner=j, off=(dx,dy)), ...]
# 감지: 우주선 중심과 끝점 거리 < 22 + Reach 18. 짝 끝점은 78프레임(1.3초) 쿨다운. 속도 유지.
# lag=1: 겹침을 본 다음 프레임 이동 뒤에 순간이동(엔진 Area 시그널 지연 모델, sim5와 같다). 해법은 lag 0·1 모두 WIN인 것만 쓴다.
import numpy as np
from sim9 import DT, TH, REACH, HULL_R, HB, AST_R, _g, _seg_dist, ast_xy, bodies
WH_R = 22.0


def run(lay, A, B, L=0, A2=None, B2=None, grav=True, maxf=2400, trace=False, lag=0, worm_on=True):
    A = np.atleast_1d(np.asarray(A)); B = np.atleast_1d(np.asarray(B)); n = len(A)
    if A2 is None: A2 = np.zeros(n, int); B2 = np.zeros(n, int)
    vmax = lay.get('vmax', 410.0); BB = bodies(lay); goal = lay.get('G'); star = lay.get('star')
    W = lay.get('worm', []) if worm_on else []
    wb = lay.get('wb', (0, 0, 1152, 648))
    x = np.full(n, float(lay['ship'][0])); y = np.full(n, float(lay['ship'][1]))
    vx = np.zeros(n); vy = np.zeros(n); rot = np.full(n, np.arctan2(lay['v0'][1], lay['v0'][0]))
    fuel = np.full(n, float(lay['fuel'])); res = np.zeros(n, int); fr = np.zeros(n, int)
    got = np.zeros(n, bool); peak = np.zeros(n); launched = False; tr = []
    cool = np.zeros((len(W), n), int); pend = np.full(n, -1); warped = np.zeros(n, int)
    for f in range(maxf):
        act = res == 0
        if not act.any(): break
        if f < L: continue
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
        cool = np.maximum(0, cool - 1)
        for j, w in enumerate(W):  # 지연된 순간이동
            hit = act & (pend == j); q = W[w['partner']]['p']
            x = np.where(hit, q[0]+w['off'][0], x); y = np.where(hit, q[1]+w['off'][1], y); pend[hit] = -1
        peak = np.where(act, np.maximum(peak, np.hypot(vx, vy)), peak)
        if star is not None: got |= act & (np.hypot(x-star[0], y-star[1]) < 16+REACH)
        checks = [(c, _seg_dist(x, y, rot, px, py) < b*HB + HULL_R) for (px, py, b, r, s, md, c) in BB]
        for a in lay.get('ast', []):
            axy = ast_xy(a, f); checks.append((6, _seg_dist(x, y, rot, axy[0], axy[1]) < AST_R + HULL_R))
        if goal is not None: checks.append((1, np.hypot(x-goal[0], y-goal[1]) < 26+REACH))
        checks.append((4, ~((x >= wb[0]-160) & (x <= wb[0]+wb[2]+160) & (y >= wb[1]-160) & (y <= wb[1]+wb[3]+160))))
        for code, c in checks:
            hit = act & c & (res == 0); res[hit] = code; fr[hit] = f+1
        act = res == 0
        for j, w in enumerate(W):
            hit = act & (pend < 0) & (cool[j] <= 0) & (np.hypot(x-w['p'][0], y-w['p'][1]) < WH_R+REACH)
            cool[w['partner']] = np.where(hit, 78, cool[w['partner']]); warped += hit
            if lag: pend[hit] = j
            else:
                q = W[w['partner']]['p']
                x = np.where(hit, q[0]+w['off'][0], x); y = np.where(hit, q[1]+w['off'][1], y)
        if trace: tr.append((x.copy(), y.copy(), vx.copy(), vy.copy(), warped.copy()))
    return dict(res=res, fr=fr, used=1-fuel/lay['fuel'], got=got, peak=peak, tr=tr, warped=warped)
