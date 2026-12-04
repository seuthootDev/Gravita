# T26 Stage 13(충전 정거장 입문) 배치 탐색. 정지 배치(출발 + 행성 하나 + 정거장 하나), 출발 L=0, 추진 한 구간 [A, A+N).
# N은 지급량보다 길 수 있다(꾹 누르고 있으면 정거장에서 채워진 연료로 다시 밀린다).
# 좋은 칸 = 정상(N)에서 연료 70~95%로 닿고, 정거장 끔·중력 끔으로는 어떤 추진으로도 못 닿는 칸.
# WIN은 행성 중심에서 72px 이상 떨어진 궤적만(스치듯 지나는 길 제외), Goal은 행성에서 180px 이상.
# 점수 = Goal 칸의 (A × N) 70~95% WIN 덩어리 침식 크기. 사용: python t26r.py <seed> <n>
import sys, time, numpy as np, sim11 as S
from scipy.ndimage import binary_erosion, binary_dilation
CELL = 24
AS = np.arange(0, 121, 8)
def cells(lay, lens, maxf=900, **kw):
    AA, NN = np.meshgrid(AS, lens); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=maxf, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
    H = np.zeros((648//CELL+1, 1152//CELL+1, len(A)), bool)
    gx = np.round(X/CELL).astype(int); gy = np.round(Y/CELL).astype(int)
    m = alive & (gx >= 0) & (gx < H.shape[1]) & (gy >= 0) & (gy < H.shape[0])
    fi, si = np.nonzero(m); H[gy[fi, si], gx[fi, si], si] = True
    p = lay['planets'][0]['p']; D = np.where(alive, np.hypot(X-p[0], Y-p[1]), 1e9)
    o['dmin'] = D.min(0)
    return H, A, N, o
def rect_dist(px, py, x0, y0, x1, y1):
    return np.hypot(max(x0-px, 0, px-x1), max(y0-py, 0, py-y1))
def score(lay, top=3):
    F = int(round(lay['fuel']*60)); lens = np.arange(0, int(F*1.3)+40, 3)
    Hn, A, N, o = cells(lay, lens)
    if not (o['charge_f'] >= 0).any(): return []
    Hc, _, _, _ = cells(lay, np.arange(0, F+1, 3), charger_on=False)
    Hg, _, _, _ = cells(lay, lens, grav=False)
    used = o['used']; okf = (used >= 0.7) & (used <= 0.95) & (o['dmin'] >= 72)
    oo = binary_dilation(Hc.any(2) | Hg.any(2), iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 120)) & ~((xs > 660) & (ys > 440))
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > 180
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    for c in lay['charger']: ok &= np.hypot(xs-c[0], ys-c[1]) > 120
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        W = (Hn[gy, gx] & okf).reshape(len(lens), len(AS))
        e = binary_erosion(W, np.ones((3, 3), bool), border_value=0)
        if W.sum(): out.append((int(e.sum()), int(W.sum()), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]
def gen(rng):
    while True:
        sx = rng.uniform(80, 340); sy = rng.uniform(130, 540)
        cls = int(rng.choice([0, 1, 2])); R = (200, 240, 280)[cls]
        px = rng.uniform(300, 900); py = rng.uniform(120, 470)
        if rect_dist(px, py, 688, 480, 1128, 632) < R + 4: continue
        ang = rng.uniform(-0.7, 0.7); sp = rng.uniform(40, 110)
        if rng.random() < 0.6:  # 첫 곧은 길 위
            d = rng.uniform(140, 420); cx = sx + d*np.cos(ang); cy = sy + d*np.sin(ang)
        else:
            cx = rng.uniform(300, 1050); cy = rng.uniform(80, 460)
        if not (60 < cx < 1090 and 60 < cy < 460) or np.hypot(cx-px, cy-py) < 90: continue
        return dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))),
                    fuel=float(rng.choice([0.8, 1.0, 1.2, 1.5])), planets=[dict(p=(round(px), round(py)), cls=cls)],
                    charger=[(round(cx), round(cy))])
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); n = int(sys.argv[2]); t0 = time.time(); res = []
    for i in range(n):
        lay = gen(rng); s = score(lay)
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:6]: print(r[0], r[1], r[2])
    print('time', round(time.time()-t0, 1))
