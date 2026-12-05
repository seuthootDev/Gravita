# T31 Stage 16(얼음 입문) 배치 탐색. 정지 배치(출발 + 얼음 행성 하나), 출발 L=0, 추진 한 구간 [A, A+N).
# 좋은 칸 = 얼음 켬에서 연료 70~95%로 닿고(WIN 궤적이 행성 중심에서 몸체 + 25 이상), 중력 끔으로는 어떤 추진으로도 못 닿고,
#  얼음 끔에서만 닿는 계획(느리게/깊게 = 서리에 붙잡힘)이 많은 칸. 연료 70% 미만으로 닿는 얼음 켬 계획은 적어야 한다.
# 속도 상한(vmax, StageBase.max_speed)도 흔든다: 상한에 닿으면 여러 추진 길이가 같은 속도가 되어 창이 넓어진다.
# 점수 = min(Goal 칸 WIN 계획 수, 얼음 끔에서만 닿는 계획 수) — 창도 넓고 얼음이 결과를 많이 바꾸는 칸.
#  (침식 점수는 A 간격 8·N 간격 3 격자에서 늘 0~7이라 버렸다. 고른 뒤 t31g.py로 정밀 평가한다.) 사용: python t31r.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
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
    F = int(round(lay['fuel']*60)); lens = np.arange(0, F+1, 3)
    Hn, A, N, o = cells(lay, lens)
    Hi, _, _, oi = cells(lay, lens, ability_on=False)
    Hg, _, _, _ = cells(lay, lens, grav=False)
    body = S.PLANET[lay['planets'][0]['cls']][0]
    used = o['used']; okf = (used >= 0.7) & (o['dmin'] >= body + 40)
    low = used < 0.7
    oo = binary_dilation(Hg.any(2), iterations=2)
    ys, xs = np.mgrid[0:oo.shape[0], 0:oo.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    for p in lay['planets']: ok &= np.hypot(xs-p['p'][0], ys-p['p'][1]) > 180
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    out = []
    for gy, gx in zip(*np.nonzero(~oo & ok)):
        h = Hn[gy, gx]; W = (h & okf).reshape(len(lens), len(AS))
        if W.sum() < 6: continue
        iceonly = int((Hi[gy, gx] & ~h).sum()); nlow = int((h & low).sum())
        idle_off = bool(Hi[gy, gx][(A == 0) & (N == 0)].any())
        if iceonly < 8 or nlow > W.sum() * 0.15: continue
        e = binary_erosion(W, np.ones((3, 3), bool), border_value=0)
        out.append((min(int(W.sum()), iceonly), int(W.sum()), iceonly, nlow, idle_off, gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]
def gen(rng):
    while True:
        sx = rng.uniform(80, 340); sy = rng.uniform(130, 540)
        if sx < 370 and sy < 140: continue
        cls = int(rng.choice([1, 2])); R = (200, 240, 280)[cls]
        px = rng.uniform(350, 900); py = rng.uniform(140, 470)
        if rect_dist(px, py, 688, 480, 1128, 632) < R + 4: continue
        if np.hypot(px-sx, py-sy) < 260: continue
        ang = np.arctan2(py-sy, px-sx) + rng.uniform(-0.6, 0.6); sp = rng.uniform(40, 130)
        return dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))),
                    fuel=float(rng.choice([0.8, 1.0, 1.2, 1.5])), vmax=float(rng.choice([410, 320, 280, 250, 220])), planets=[dict(p=(round(px), round(py)), cls=cls, ab='ice')])
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:5]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
