# T43 Stage 21(자기장 입문) 배치 탐색. 정지 배치(출발 + 자기장 행성 하나), 출발 L=0, 추진 한 구간 [A, A+N).
# 좋은 칸 = 자기장 켬에서 연료 70~95%로 닿고(WIN 궤적이 행성 몸체 + 40 이상 떨어짐),
#  자기장 끔(ability_on=False)으로는 어떤 추진으로도 못 닿고, 행성 제거(중력·자기장 끔)로도 못 닿는 칸.
#  "behind" = Goal이 출발에서 볼 때 행성 뒤쪽(출발→행성 방향과 행성→Goal 방향 사이 각이 작다) = 행성을 돌아가야 한다.
# 점수 = WIN 계획 수 × (behind면 2). 사용: python t43r.py <seed> <seconds>
import sys, time, numpy as np, sim12 as S
from scipy.ndimage import binary_dilation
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
    Hm, _, _, _ = cells(lay, lens, ability_on=False)
    Hg, _, _, _ = cells(lay, lens, grav=False, ability_on=False)
    body = S.PLANET[lay['planets'][0]['cls']][0]
    used = o['used']; okf = (used >= 0.7) & (o['dmin'] >= body + 40)
    low = used < 0.7
    bad = binary_dilation(Hg.any(2) | Hm.any(2), iterations=2)
    ys, xs = np.mgrid[0:bad.shape[0], 0:bad.shape[1]] * CELL
    ok = (xs > 60) & (xs < 1092) & (ys > 60) & (ys < 588) & ~((xs < 400) & (ys < 140)) & ~((xs > 660) & (ys > 440))
    p = lay['planets'][0]['p']; ok &= np.hypot(xs-p[0], ys-p[1]) > 170
    ok &= np.hypot(xs-lay['ship'][0], ys-lay['ship'][1]) > 250
    a0 = np.arctan2(p[1]-lay['ship'][1], p[0]-lay['ship'][0])
    out = []
    for gy, gx in zip(*np.nonzero(~bad & ok)):
        h = Hn[gy, gx]; W = h & okf
        if W.sum() < 8: continue
        nlow = int((h & low).sum())
        if nlow > W.sum() * 0.15: continue
        a1 = np.arctan2(gy*CELL-p[1], gx*CELL-p[0]); da = abs((a1-a0+np.pi) % (2*np.pi) - np.pi)
        behind = da < 0.7
        nA = int(W.reshape(len(lens), len(AS)).any(0).sum())
        out.append((int(W.sum()) * (2 if behind else 1), int(W.sum()), nA, nlow, round(float(da), 2), gx*CELL, gy*CELL))
    out.sort(reverse=True)
    return out[:top]


def gen(rng):
    while True:
        sx = rng.uniform(80, 340); sy = rng.uniform(130, 540)
        if sx < 370 and sy < 140: continue
        cls = int(rng.choice([0, 1, 2])); R = (200, 240, 280)[cls]
        px = rng.uniform(420, 820); py = rng.uniform(170, 450)
        if rect_dist(px, py, 688, 480, 1128, 632) < 120: continue
        if np.hypot(px-sx, py-sy) < 280: continue
        ang = np.arctan2(py-sy, px-sx) + rng.uniform(-0.5, 0.5); sp = rng.uniform(50, 140)
        return dict(ship=(round(sx), round(sy)), v0=(round(sp*np.cos(ang)), round(sp*np.sin(ang))),
                    fuel=float(rng.choice([0.8, 1.0, 1.2, 1.5])), vmax=float(rng.choice([410, 320, 280, 250])),
                    planets=[dict(p=(round(px), round(py)), cls=cls, ab='mag', spin=int(rng.choice([1, -1])))])


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); res = []; k = 0
    while time.time() - t0 < secs:
        lay = gen(rng); s = score(lay); k += 1
        if s: res.append((s[0][0], s, lay))
    res.sort(key=lambda r: -r[0])
    for r in res[:5]: print(r[0], r[1], r[2])
    print('n', k, 'time', round(time.time()-t0, 1))
