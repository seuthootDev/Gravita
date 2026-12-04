# T25 Stage 12(반사판 입문) 배치 탐색. 정지 배치(행성 하나 + 반사판 하나), 출발 L=0, 추진 [A, A+len).
# 좋은 칸 = 정상(N)에서만 닿고, 반사판 끔·중력 끔으로는 어떤 추진으로도 못 닿고, 저연료(<LOWF)로도 못 닿는 칸.
# 점수 = Goal 칸의 (시작 A × 길이) WIN 덩어리 침식 크기. 사용: python t25r.py <seed> <n>
import sys, time, numpy as np, sim11 as S
from scipy.ndimage import binary_erosion, binary_dilation
CELL = 24; LOWF = 0.6
AS = np.arange(0, 181, 6)
def cells(lay, lens, maxf=900, **kw):
    AA, NN = np.meshgrid(AS, lens); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(A)), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    return H, A, N, o
def rect_dist(px, py, x0, y0, x1, y1):
    return np.hypot(max(x0-px, 0, px-x1), max(y0-py, 0, py-y1))
def score(lay, top=3):
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1, 3)
    Hn, A, N, _ = cells(lay, lens)
    Hr, _, _, _ = cells(lay, lens, refl_on=False)
    Hg, _, _, _ = cells(lay, lens, grav=False)
    low = N < LOWF*F
    lc = binary_dilation(Hn[:, :, low].any(2), iterations=1)
    oo = binary_dilation(Hr.any(2) | Hg.any(2), iterations=3)
    cand = ~lc & ~oo
    ys, xs = np.mgrid[0:cand.shape[0], 0:cand.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 120)) & ~((xs > 660) & (ys > 440))
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > 110
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    out = []
    for gy, gx in zip(*np.nonzero(cand & ok)):
        W = Hn[gy, gx].reshape(len(lens), len(AS))
        e = binary_erosion(W, np.ones((5, 3), bool), border_value=0)
        out.append((int(e.sum()), int(W.sum()), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]
def gen(rng):
    while True:
        sx = rng.uniform(80, 340); sy = rng.uniform(130, 540)
        if sx < 380 and sy < 110: continue
        cls = int(rng.choice([0, 1])); R = S.PLANET[cls][1] if False else (200, 240)[cls]
        px = rng.uniform(300, 860); py = rng.uniform(140, 480)
        if rect_dist(px, py, 688, 480, 1128, 632) < R + 4: continue
        rx = rng.uniform(450, 1080); ry = rng.uniform(70, 460); rl = float(rng.choice([140, 180, 220]))
        if np.hypot(rx-px, ry-py) < 150: continue
        if 660 < rx < 1140 and ry > 440: continue
        ang = rng.uniform(-0.6, 0.6); sp = rng.uniform(50, 120)
        return dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))),
                    fuel=float(rng.choice([1.0, 1.5, 2.0])), planets=[dict(p=(round(px), round(py)), cls=cls)],
                    refl=[dict(p=(round(rx), round(ry)), ang=round(float(rng.uniform(0, np.pi)), 2), len=rl)])
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time(); res = []
    for i in range(n):
        lay = gen(rng); s = score(lay)
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:6]: print(r[0], r[1], r[2])
    print('time', round(time.time()-t0, 1))
