# T28 Stage 15 탐색 4 ('한 번 꾹', Stage 13 핵심 재사용). 출발 → (꾹 누른 채) 나가는 길 위 정거장에서 급유 → 반사판 →
# 펄서가 박자로 휘게 한 방향 → Large 행성 옆(느리면 붙잡힘) → Goal. 계획 = 출발 L(펄서 한 주기) × 추진 길이 N(한 구간, F보다 길 수 있음).
# 나쁜 칸 = 정거장 끔(N ≤ F)·펄서 끔·늘 켜짐·반사판 끔·중력 끔으로 닿는 칸. 사용: python t28o.py <seed> <n>
import sys, time, numpy as np, sim11 as S
from scipy.ndimage import binary_dilation, binary_erosion
CELL = 24; SH = (648//CELL+1, 1152//CELL+1); MAXF = 1000


def hits(lay, Ls, Ns, **kw):
    LL, NN = np.meshgrid(Ls, Ns, indexing='ij'); L = LL.ravel(); N = NN.ravel()
    H = np.zeros(SH + (len(L),), bool); used = np.zeros(len(L))
    for li in np.unique(L):
        idx = np.where(L == li)[0]
        o = S.run(lay, np.full(len(idx), li), li + N[idx], L=int(li), maxf=int(li)+MAXF, trace=True, **kw)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
        alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
        gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
        m = alive & (gx >= 0) & (gx < SH[1]) & (gy >= 0) & (gy < SH[0])
        fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], idx[si]] = True; used[idx] = o['used']
    return H.reshape(SH + LL.shape), used.reshape(LL.shape)


def rect_dist(px, py, x0, y0, x1, y1):
    return np.hypot(max(x0-px, 0, px-x1), max(y0-py, 0, py-y1))


def score(lay, top=3):
    F = int(round(lay['fuel']*60)); pu = lay['pulsar'][0]; per = int(round((pu['on']+pu['off'])*60))
    Ls = np.arange(0, per, 6); Ns = np.arange(0, int(F*1.35), 3)
    Hn, U = hits(lay, Ls, Ns)
    okN = (U >= 0.7) & (U <= 0.95)
    if not (Hn & okN[None, None]).any(): return []
    bad = hits(lay, Ls, Ns[Ns <= F], charger_on=False)[0].any((2, 3))
    on = dict(lay, pulsar=[dict(pu, on=9.0, off=0.0)])
    for ly, kw, L2 in ((lay, dict(pulsar_on_flag=False), Ls[:1]), (on, {}, Ls[:1]), (lay, dict(grav=False), Ls[:1]), (lay, dict(refl_on=False), Ls[::3])):
        bad |= hits(ly, L2, Ns, **kw)[0].any((2, 3))
    bad = binary_dilation(bad, iterations=1)
    ys, xs = np.mgrid[0:SH[0], 0:SH[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 120)) & ~((xs > 660) & (ys > 440))
    ok &= np.hypot(xs-pu['p'][0], ys-pu['p'][1]) > 110
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 200
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > 150
    out = []
    for gy, gx in zip(*np.nonzero(~bad & ok)):
        W = Hn[gy, gx] & okN
        if W.sum() >= 4:
            e = binary_erosion(W, np.ones((2, 3), bool), border_value=0)  # L 6×2, N 3×3 덩어리
            out.append((int(e.sum()), int(W.sum()), int(W.any(1).sum()), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]


def gen(rng):
    while True:
        sx = rng.uniform(110, 300); sy = rng.uniform(150, 500); ang = rng.uniform(-0.35, 0.35); sp = rng.uniform(45, 85)
        dx, dy = np.cos(ang), np.sin(ang)
        d = rng.uniform(170, 250); cx = sx + dx*d; cy = sy + dy*d
        rx = rng.uniform(820, 1060); ry = sy + np.tan(ang)*(rx - sx); rl = float(rng.choice([180, 220, 260]))
        if ry - rl/2 < 20 or ry + rl/2 > 630 or (660 < rx and ry + rl/2 > 450): continue
        rang = round(float(np.pi/2 + rng.uniform(-0.5, 0.5)), 2)
        tx, ty = np.cos(rang+np.pi/2), np.sin(rang+np.pi/2); vn = dx*tx + dy*ty; ox, oy = dx - 2*vn*tx, dy - 2*vn*ty
        if ox > -0.2: continue
        t = rng.uniform(0.45, 0.85); side = rng.choice([-1, 1])*rng.uniform(130, 230)
        px = sx + (rx-sx)*t - dy*side; py = sy + (ry-sy)*t + dx*side
        if not (50 < px < 1100 and 50 < py < 600) or rect_dist(px, py, 688, 480, 1128, 632) < 40 or rect_dist(px, py, 0, 0, 380, 110) < 30: continue
        d3 = rng.uniform(250, 480); s3 = rng.choice([-1, 1])*rng.uniform(100, 220)
        qx = rx + ox*d3 - oy*s3; qy = ry + oy*d3 + ox*s3
        if not (140 < qx < 1010 and 110 < qy < 540) or rect_dist(qx, qy, 688, 480, 1128, 632) < 100 or rect_dist(qx, qy, 0, 0, 380, 110) < 80: continue
        # 나가는 길이 행성 영향권(280) 밖, 펄서와 행성 떨어짐
        tt = np.clip(((qx-sx)*(rx-sx)+(qy-sy)*(ry-sy))/((rx-sx)**2+(ry-sy)**2), 0, 1)
        if np.hypot(qx-sx-tt*(rx-sx), qy-sy-tt*(ry-sy)) < 290 or np.hypot(qx-px, qy-py) < 300: continue
        return dict(margin=10, ship=(round(sx), round(sy)), v0=(round(sp*dx), round(sp*dy)), fuel=float(rng.choice([1.0, 1.25, 1.5])),
                    pulsar=[dict(p=(round(px), round(py)), on=float(rng.choice([1.0, 1.5])), off=float(rng.choice([1.5, 2.0])), phase=0.0)],
                    refl=[dict(p=(round(rx), round(ry)), ang=rang, len=rl)], charger=[(round(cx), round(cy))],
                    planets=[dict(p=(round(qx), round(qy)), cls=2)])


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time()
    for i in range(n):
        if time.time() - t0 > 250: break
        lay = gen(rng); s = score(lay)
        if s and s[0][1] >= 6: print('HIT', s[0][0], s, lay, flush=True)
    print('time', round(time.time()-t0, 1), flush=True)
