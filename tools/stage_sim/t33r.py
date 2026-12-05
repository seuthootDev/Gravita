# T33 Stage 18(얼음 + 화염) 배치 탐색: 화염 행성 하나 + 얼음 행성 하나 + 출발 무작위, 칸 지도(Goal 후보 칸).
#  점수 = min(WIN(연료 70% 이상), 얼음 끔에서만 닿는 수, 화염 끔에서만 닿는 수, 창 A 칸 수×6). 중력 끔으로 닿는 칸 제외, 방치는 실패.
#  chain = 둘 다 켬이면 HEAT인데 얼음만 끄면 닿는 계획 수(서리 감속 → 화염 곁 과열 사슬). 사용: python t33r.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from scipy.ndimage import binary_dilation
CELL = 24
SCORE = 'both'
MODE = -1  # main에서 argv[3]으로 바꾼다. 0 화염 곁 출발, 1 얼음 곁, 2 멀리서, -1 섞음
AS = np.arange(0, 241, 8)
UI = [(688, 470, 1152, 648), (0, 580, 390, 620)]  # 아이템 바·출발 패널, 왼쪽 아래 안내
def circ_rect(cx, cy, r, rc):
    qx = min(max(cx, rc[0]), rc[2]); qy = min(max(cy, rc[1]), rc[3]); return np.hypot(cx-qx, cy-qy) < r
def strip(lay, ab):
    l = dict(lay); l['planets'] = [dict(p, ab=None) if p.get('ab') == ab else p for p in lay['planets']]; return l
def cells(lay, lens, maxf=1200, **kw):
    AA, NN = np.meshgrid(AS, lens); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(A)), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    return H, A, N, o
def score(lay, top=3):
    idle = S.run(lay, [0], [0], L=0, maxf=1500)
    if idle['res'][0] in (0, 1): return []
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1, 3)
    Hn, A, N, o = cells(lay, lens)
    if (o['res'] == 8).sum() < 10: return []  # 화염이 결과를 바꿔야 한다
    Hi, _, _, _ = cells(strip(lay, 'ice'), lens); Hf, _, _, _ = cells(strip(lay, 'fire'), lens)
    Hg, _, _, _ = cells(lay, lens, grav=False)
    okf = o['used'] >= 0.7; low = o['used'] < 0.7
    oo = binary_dilation(Hg.any(2), iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > S.PLANET[p['cls']][0] + 110
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        h = Hn[gy, gx]; W = h & okf
        if W.sum() < 6 or (h & low).sum() > W.sum()*0.15: continue
        io = int((Hi[gy, gx] & ~h).sum()); fo = int((Hf[gy, gx] & ~h).sum())
        chain = int((Hi[gy, gx] & ~h & (o['res'] == 8)).sum())
        chain2 = int((Hi[gy, gx] & Hf[gy, gx] & ~h & (o['res'] == 8)).sum())  # 둘 중 하나만 꺼도 닿는 과열 = 순수 사슬
        nA = len(set(A[W].tolist()))
        ion = int((W & ~Hi[gy, gx]).sum())  # 서리가 있어야만 닿는 WIN(서리 = 브레이크)
        if SCORE == 'wait':  # 일찍 밀면 서리(얼음 끔에서만 닿음), 늦게 밀면 과열(화염 끔에서만 닿음), 창은 그 사이
            a0, a1 = int(A[W].min()), int(A[W].max())
            early = int((Hi[gy, gx] & ~h & (A < a0)).sum()); late = int((Hf[gy, gx] & ~h & (A > a1)).sum())
            io, fo = early, late
            sc = min(int(W.sum()), early, late, nA*6) if a0 >= 16 else 0
        elif SCORE == 'brake': sc = min(int(W.sum()), ion*2, fo, nA*6)
        else: sc =  min(int(W.sum()), 2*chain2, nA*6) if SCORE == 'chain2' else min(int(W.sum()), 2*chain, nA*6) if SCORE == 'chain' else min(int(W.sum()), io, fo, nA*6) + min(chain, 10)
        out.append((sc, nA, int(W.sum()), io, fo, chain, chain2, ion, int(idle['res'][0]), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]
def gen(rng):
    if MODE == 5:  # Stage 17 화염 부분 고정(검증된 묶인 출발) + 얼음 무작위
        while True:
            ci = int(rng.choice([0, 1, 2])); bi, Ri = S.PLANET[ci][:2]; pi = rng.uniform([120, 120], [1000, 470])
            if np.hypot(pi[0]-428, pi[1]-342) < 130 + bi + S.FROST_MARGIN + 20: continue
            if np.hypot(pi[0]-428, pi[1]-196) < bi + S.FROST_MARGIN + 20: continue
            if any(circ_rect(pi[0], pi[1], Ri, rc) for rc in UI): continue
            return dict(ship=(428, 196), v0=(160, 0), fuel=float(rng.choice([0.5, 0.6, 0.7, 0.8])),
                        planets=[dict(p=(428, 342), cls=1, ab='fire'), dict(p=(round(pi[0]), round(pi[1])), cls=ci, ab='ice')])
    while True:
        cf = int(rng.choice([1, 2])); ci = int(rng.choice([0, 1, 2]))
        pf = rng.uniform([280, 160], [880, 440]); pi = rng.uniform([280, 160], [880, 440])
        bf, Rf = S.PLANET[cf][:2]; bi, Ri = S.PLANET[ci][:2]
        if np.hypot(*(pf-pi)) < bf+S.HEAT_MARGIN + bi+S.FROST_MARGIN + 30: continue
        if any(circ_rect(p[0], p[1], R, rc) for p, R in ((pf, Rf), (pi, Ri)) for rc in UI): continue
        if np.hypot(*(pf-pi)) > Rf + Ri + 40: continue  # 서로 가까이(얼음이 화염 곁 길에 걸리게)
        mode = MODE if MODE >= 0 else rng.integers(3)
        if mode == 4:  # 화염 곁 묶인 출발 + 탈출 방향(접선 앞쪽)에 얼음
            th = rng.uniform(0, 2*np.pi); r0 = rng.uniform(140, Rf-10); sg = rng.choice([-1, 1])
            s = np.sqrt(S.PLANET[cf][2]/r0) * rng.uniform(0.55, 0.95)
            sx, sy = pf + r0*np.array([np.cos(th), np.sin(th)]); t = np.array([-np.sin(th), np.cos(th)])*sg; vx, vy = t*s
            a = rng.uniform(-1.0, 1.0); u = np.array([t[0]*np.cos(a)-t[1]*np.sin(a), t[0]*np.sin(a)+t[1]*np.cos(a)])
            pi = np.array([sx, sy]) + u*rng.uniform(220, 380)
            if not (150 < pi[1] < 450 and 200 < pi[0] < 950): continue
            if np.hypot(*(pf-pi)) < bf+S.HEAT_MARGIN + bi+S.FROST_MARGIN + 30: continue
            if any(circ_rect(pi[0], pi[1], Ri, rc) for rc in UI): continue
        if mode == 4: pass
        elif mode < 2:  # 한 행성 곁에서 접선 출발(원궤도보다 느리게 = 묶인 궤도)
            c, R = (pf, Rf) if mode == 0 else (pi, Ri)
            th = rng.uniform(0, 2*np.pi); r0 = rng.uniform(140, R-10)
            s = np.sqrt(S.PLANET[cf if mode == 0 else ci][2]/r0) * rng.uniform(0.5, 1.0) * rng.choice([-1, 1])
            sx, sy = c + r0*np.array([np.cos(th), np.sin(th)]); vx, vy = -np.sin(th)*s, np.cos(th)*s
        elif mode == 3:  # 얼음 너머에서 서리 가장자리를 향해(길 = 얼음 → 화염)
            u = (pi-pf)/np.hypot(*(pi-pf)); a = rng.uniform(-0.6, 0.6); u = np.array([u[0]*np.cos(a)-u[1]*np.sin(a), u[0]*np.sin(a)+u[1]*np.cos(a)])
            sx, sy = pi + u*rng.uniform(170, 320); perp = np.array([-u[1], u[0]]) * rng.choice([-1, 1])
            tgt = pi + perp*(bi+S.FROST_MARGIN)*rng.uniform(0.3, 1.4); d = tgt-(sx, sy); s = rng.uniform(80, 280); vx, vy = d/np.hypot(*d)*s
        else:  # 멀리서 두 행성 사이 어딘가를 향해
            sx, sy = rng.uniform([60, 60], [1090, 590]); tgt = (pf+pi)/2 + rng.uniform(-150, 150, 2)
            d = tgt - (sx, sy); s = rng.uniform(80, 280); vx, vy = d/np.hypot(*d)*s
        if sx < 60 or sx > 1090 or sy < 50 or sy > 600 or (sx < 380 and sy < 140) or (sx > 680 and sy > 470): continue
        if min(np.hypot(sx-pf[0], sy-pf[1]) - bf - S.HEAT_MARGIN, np.hypot(sx-pi[0], sy-pi[1]) - bi - S.FROST_MARGIN) < 5: continue
        return dict(ship=(round(sx), round(sy)), v0=(round(vx), round(vy)), fuel=float(rng.choice([0.5, 0.6, 0.8, 1.0, 1.2])),
                    planets=[dict(p=(round(pf[0]), round(pf[1])), cls=cf, ab='fire'), dict(p=(round(pi[0]), round(pi[1])), cls=ci, ab='ice')])
if __name__ == '__main__':
    MODE = int(sys.argv[3]) if len(sys.argv) > 3 else -1
    SCORE = sys.argv[4] if len(sys.argv) > 4 else 'both'
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:4]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
