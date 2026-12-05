# T28 Stage 15 배치 탐색 2 ('박자 문' 구조). 펄서가 출발점 옆에 있어 출발 순간 켜져 있으면 처음 방향이 꺾인다.
# 출발 → 반사판에 튕김 → 정거장 급유 → 둘째 추진으로 행성 옆을 지나(느리면 붙잡힘) Goal.
# 계획 = 출발 L × 첫 추진 n1 × 둘째 추진 n2(정거장 다음 프레임부터). 정상 = n2 ∈ {끝까지, 급유량}.
# 정거장 끔 = n1+n2 ≤ 지급량(n2 ∈ {0, 반, 남은 전부}). 펄서 끔·늘 켜짐(L 무관)·반사판 끔·중력 끔으로 닿는 칸은 뺀다.
# 사용: python t28s.py <seed> <n>
import sys, time, numpy as np, sim11 as S
from scipy.ndimage import binary_erosion, binary_dilation
CELL = 24; MAXF = 1100; SH = (648//CELL+1, 1152//CELL+1)


def seg(lay, L, n1, n2, trace=False, **kw):
    A = np.full(len(n1), L); o1 = S.run(lay, A, L+n1, L=L, maxf=L+MAXF)
    A2 = np.where(o1['charge_f'] >= 0, o1['charge_f']+1, 10**7)
    o = S.run(lay, A, L+n1, L=L, A2=A2, B2=A2+n2, maxf=L+MAXF, trace=trace, **kw); o['cf'] = o1['charge_f']
    return o


def hits(lay, L, n1, n2, **kw):
    """칸마다 지나는 계획 표시 (SH + (n,)) bool."""
    o = seg(lay, L, n1, n2, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < SH[1]) & (gy >= 0) & (gy < SH[0])
    H = np.zeros(SH + (len(n1),), bool); fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    return H, o


def rect_dist(px, py, x0, y0, x1, y1):
    return np.hypot(max(x0-px, 0, px-x1), max(y0-py, 0, py-y1))


def score(lay, Lstep=10, nstep=6, top=3):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    n1s = np.arange(6, F+1, nstep); Ls = np.arange(0, per, Lstep)
    # 빠른 예비 검사: 급유가 충분히 일어나는가
    o = seg(lay, Ls[0], n1s, np.full(len(n1s), 10**6))
    o2 = seg(lay, Ls[len(Ls)//2], n1s, np.full(len(n1s), 10**6))
    if (o['cf'] >= 0).sum() + (o2['cf'] >= 0).sum() < 3: return []
    good = np.zeros(SH + (len(Ls), len(n1s)), bool); bad = np.zeros(SH, bool)
    n2r = int(round(0.3*F))
    for i, L in enumerate(Ls):
        for n2 in (10**6, n2r):
            H, _ = hits(lay, L, n1s, np.full(len(n1s), n2)); good[:, :, i, :] |= H
        a = np.concatenate([n1s, n1s, n1s]); b = np.concatenate([np.zeros_like(n1s), (F-n1s)//2, F-n1s])
        Hc, _ = hits(lay, L, a, b, charger_on=False); bad |= Hc.any(2)
        if i % 3 == 0:
            Hr, _ = hits(lay, L, n1s, np.full(len(n1s), 10**6), refl_on=False); bad |= Hr.any(2)
    on = dict(lay, pulsar=[dict(pu, on=9.0, off=0.0)])
    for ly, kw in ((lay, dict(pulsar_on_flag=False)), (on, {}), (lay, dict(grav=False))):
        H, _ = hits(ly, 0, n1s, np.full(len(n1s), 10**6), **kw); bad |= H.any(2)
    bad = binary_dilation(bad, iterations=1)
    ys, xs = np.mgrid[0:SH[0], 0:SH[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 120)) & ~((xs > 660) & (ys > 440))
    ok &= np.hypot(xs-pu['p'][0], ys-pu['p'][1]) > 110
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 200
    for c in lay['charger']: ok &= np.hypot(xs-c[0], ys-c[1]) > 100
    for p in lay.get('planets', []): ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > 140
    out = []
    for gy, gx in zip(*np.nonzero(~bad & ok)):
        W = good[gy, gx]
        if W.sum() >= 3:
            e = binary_erosion(W, np.ones((2, 2), bool), border_value=0)
            out.append((int(e.sum()), int(W.sum()), int(W.any(1).sum()), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]


def gen(rng):
    while True:
        sx = rng.uniform(120, 320); sy = rng.uniform(170, 480)
        ang = rng.uniform(-0.45, 0.45); sp = rng.uniform(40, 90); dx, dy = np.cos(ang), np.sin(ang)
        side = rng.choice([-1, 1])*rng.uniform(150, 230); al = rng.uniform(-40, 100)
        px = sx + dx*al - dy*side; py = sy + dy*al + dx*side
        if not (40 < px < 1110 and 40 < py < 610) or rect_dist(px, py, 0, 0, 380, 110) < 40: continue
        rx = rng.uniform(850, 1080); rl = float(rng.choice([180, 220, 260]))
        ry = sy + np.tan(ang)*(rx - sx) + rng.uniform(-80, 80)
        if ry - rl/2 < 20 or ry + rl/2 > 630 or (660 < rx and ry + rl/2 > 450): continue
        rang = round(float(np.pi/2 + rng.uniform(-0.5, 0.5)), 2)
        nx, ny = np.cos(rang+np.pi/2), np.sin(rang+np.pi/2); vn = dx*nx + dy*ny; ox, oy = dx - 2*vn*nx, dy - 2*vn*ny
        if ox > -0.3: continue
        d = rng.uniform(220, 480); cx = rx + ox*d + rng.uniform(-40, 40); cy = ry + oy*d + rng.uniform(-40, 40)
        if not (380 < cx < 860 and 70 < cy < 440): continue

        def segd(qx, qy):
            t = np.clip(((qx-sx)*(rx-sx)+(qy-sy)*(ry-sy))/((rx-sx)**2+(ry-sy)**2), 0, 1)
            return np.hypot(qx-sx-t*(rx-sx), qy-sy-t*(ry-sy))
        if segd(cx, cy) < 80 or np.hypot(cx-px, cy-py) < 280: continue
        cls = int(rng.choice([1, 2])); d3 = rng.uniform(120, 320); s3 = rng.choice([-1, 1])*rng.uniform(100, 240)
        qx = cx + ox*d3 - oy*s3; qy = cy + oy*d3 + ox*s3
        if not (120 < qx < 1030 and 100 < qy < 540) or rect_dist(qx, qy, 688, 480, 1128, 632) < 90: continue
        if np.hypot(qx-px, qy-py) < 320 or segd(qx, qy) < (240, 280)[cls-1] + 10 or np.hypot(qx-rx, qy-ry) < 200: continue
        return dict(ship=(round(sx), round(sy)), v0=(round(sp*dx), round(sp*dy)), fuel=float(rng.choice([0.8, 1.0, 1.2])),
                    pulsar=[dict(p=(round(px), round(py)), on=float(rng.choice([1.0, 1.5])), off=float(rng.choice([1.5, 2.0])), phase=0.0)],
                    refl=[dict(p=(round(rx), round(ry)), ang=rang, len=rl)], charger=[(round(cx), round(cy))],
                    planets=[dict(p=(round(qx), round(qy)), cls=cls)])


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time()
    for i in range(n):
        lay = gen(rng); s = score(lay)
        if s and s[0][1] >= 4: print('HIT', s[0][0], s, lay, flush=True)
    print('time', round(time.time()-t0, 1), flush=True)
