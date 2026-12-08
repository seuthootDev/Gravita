# T70 탐색 3: 길 끝 E·방향 + Large 행성 + 반사판 무작위 → Goal 칸 점수(L 200 고정, 추진 = 길에서 내린 뒤 A × N).
#  칸 점수 = A 창(그 A에 WIN N이 있는 가장 긴 연속, 4프레임 간격). 방치·판 끔·행성 중력 끔·길 끔 닿는 칸 제외.
#  사용: python t70r.py <seed> <수>
import sys, numpy as np, time
from sim16 import run
from t70b import mk
CELL = 24; GR = 26 + 18; L0 = 200; EX = L0 + 257
AS = np.arange(-60, 300, 6); NS = np.arange(1, 61)


def cover(lay, plans, maxf=None, L=None, **kw):
    L0_ = L0 if L is None else L; maxf = EX+700 if maxf is None else maxf
    A = np.array([a for a, n in plans]); B = np.array([a+n for a, n in plans])
    o = run(lay, A, B, L=L0_, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    nx = 1400//CELL; ny = 756//CELL; cx = (np.arange(nx)+0.5)*CELL; cy = (np.arange(ny)+0.5)*CELL
    F = X.shape[0]; fr = np.where(o['res'] == 0, 10**9, o['fr'])
    valid = (np.arange(F)[:, None] + L0_) < fr[None, :] - 1
    H = np.zeros((len(plans), ny, nx), bool)
    for j in range(len(plans)):
        v = valid[:, j]; px = X[v, j][::2]; py = Y[v, j][::2]
        ix = np.floor(px/CELL).astype(int); iy = np.floor(py/CELL).astype(int)
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                jx = ix+dx; jy = iy+dy; ok = (jx >= 0) & (jx < nx) & (jy >= 0) & (jy < ny)
                jx = jx[ok]; jy = jy[ok]; d = np.hypot(px[ok]-cx[jx], py[ok]-cy[jy]) < GR
                H[j, jy[d], jx[d]] = True
    return H, o


def hudmask(lay):
    ny = 756//CELL; nx = 1400//CELL; m = np.zeros((ny, nx), bool)
    objs = [(p['p'], 200) for p in lay['planets']]
    for iy in range(ny):
        for ix in range(nx):
            x = ix*CELL+12; y = iy*CELL+12
            if (x > 690 and y > 570) or (x < 560 and y < 130) or y < 40 or y > 716 or x < 40 or x > 1360 or x < 400: m[iy, ix] = True
            for p, r in objs:
                if np.hypot(x-p[0], y-p[1]) < 110: m[iy, ix] = True
    return m


def score(lay, verbose=False):
    plans = [(EX + a, n) for a in AS for n in NS]
    H, o = cover(lay, plans)
    H = H.reshape(len(AS), len(NS), *H.shape[1:])
    idle, _ = cover(lay, [(0, 0)])
    pl = [dict(p, item='gravity_off') for p in lay['planets']]
    sub = [(EX + a, n) for a in AS[::2] for n in NS]
    Hp, _ = cover(dict(lay, planets=pl), sub); Hr, _ = cover(dict(lay, refl=[]), sub)
    gr = np.zeros_like(idle[0])
    for L in (0, 20, 60, 100, 320):
        Hg, _ = cover(lay, [(L + a, n) for a in range(0, 120, 6) for n in range(1, 61, 3)], maxf=L+900, L=L); gr |= Hg.any(0)
    off = idle[0] | Hp.any(0) | Hr.any(0) | hudmask(lay) | gr
    out = []
    for iy, ix in zip(*np.where(H.any(axis=(0, 1)) & ~off)):
        W = H[:, :, iy, ix]
        if W[AS < 0].any(): continue
        ga = W.sum(1) >= 3; r = m = 0
        for g in ga: r = r+1 if g else 0; m = max(m, r)
        out.append((m*6, int(ix*CELL+12), int(iy*CELL+12), int(W.sum()), int(ga.sum())*6))
    out.sort(reverse=True); return out


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1]))
    for k in range(int(sys.argv[2])):
        t = time.time()
        E = (int(rng.integers(700, 950)), int(rng.integers(150, 300))); ang = float(np.radians(rng.uniform(-10, 60)))
        u = np.array([np.cos(ang), np.sin(ang)]); nrm = np.array([-u[1], u[0]]) * rng.choice([-1, 1])
        P = np.array(E) + u*rng.uniform(150, 330) + nrm*rng.uniform(60, 200); P = (int(P[0]), int(P[1]))
        if not (150 < P[0] < 1250 and 180 < P[1] < 640): continue
        cls = int(rng.integers(1, 3))
        o = run(mk(E, ang, planets=[(P, cls)]), [0], [0], L=L0, maxf=EX+900, trace=True)
        pts = [(float(t[0][0]), float(t[1][0])) for k, t in enumerate(o['tr']) if k + L0 > EX + 30]
        pts = [p for p in pts if 60 < p[0] < 1340 and 60 < p[1] < 700 and np.hypot(p[0]-P[0], p[1]-P[1]) > 260 and p[0] > 420]
        if not pts: continue
        rp = pts[int(rng.integers(0, len(pts)))]; rp = (int(rp[0]), int(rp[1])); ra = float(rng.uniform(-np.pi/2, np.pi/2)); rl = int(rng.integers(120, 220))
        lay = mk(E, ang, planets=[(P, cls)], refl=[(rp, ra, rl)])
        s = score(lay)
        print('LAY', cls, E, round(ang, 3), P, rp, round(ra, 3), rl, s[:3], round(time.time()-t, 1), flush=True)
