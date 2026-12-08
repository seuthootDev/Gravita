# T61 Stage 33(폭풍 + 태양) 배치 탐색. 태양(정지, 플레어 끔 = 코로나 늘 100) + 태양 둘레를 공전하는 폭풍 + 출발 + Goal 칸(24px).
# 중력이 정지 → 길이 j의 궤적은 출발 L과 무관(시간만 밀림). 폭풍만 L에 따라 죽인다:
#   폭풍 없는 궤적을 한 번 구하고, 각 L에서 캡슐 vs 폭풍(L+t) 거리 < r*0.85 + 5 인 첫 t = 죽는 때(storm_die).
# 칸 c WIN(L, j) = 도착 t(c, j) < 죽는 t(L, j). good L = 길이 연속 15칸(step 2 = 30프레임) 또는 끝까지 꾹 WIN.
# 거름: 방치 WIN 0, 중력 끔으로 닿는 칸 제외, L < 30(시작 0.5초) WIN 0, good 창 ≥ 60, WIN 없는 틈 ≥ 36, 꾹 WIN 비율 ≤ HOLDMAX.
# python t61s.py <seed> <count> [out.jsonl] [HOLDMAX]
import sys, json, time, numpy as np
import sim14 as S
from sim9 import _seg_dist
CELL = 24; NS = 2; VMAX = 600.0; HOLDMAX = 0.3
GX, GY = np.meshgrid(np.arange(0, 1153, CELL), np.arange(0, 649, CELL))
CX = GX.ravel().astype(np.float32); CY = GY.ravel().astype(np.float32)


def traj(lay, lens, fly=900, **kw):
    n = len(lens)
    o = S.run(dict(lay, storm=[], G=None, star=None), np.zeros(n, int), lens, L=0, maxf=fly, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    VX = np.array([t[2] for t in o['tr']]); VY = np.array([t[3] for t in o['tr']])
    T = len(X); alive = np.arange(T)[:, None] < np.where(o['fr'] > 0, o['fr'] - 1, T)[None, :]
    return X, Y, VX, VY, alive, o


def arrival(X, Y, alive, step=1):
    T, n = X.shape; arr = np.full((len(CX), n), 10**9)
    for t in range(0, T, step):
        a = alive[t]
        if not a.any(): break
        d = (CX[:, None] - X[t][None, :].astype(np.float32))**2 + (CY[:, None] - Y[t][None, :].astype(np.float32))**2
        hit = (d < 44.0**2) & a[None, :] & (arr == 10**9)
        arr[hit] = t
    return arr


def storm_die(X, Y, VX, VY, alive, st, Ls):
    # 반환 (len(Ls), n): 그 L에서 길이 j가 폭풍에 닿는 첫 t(없으면 1e9).
    T, n = X.shape; out = np.full((len(Ls), n), 10**9)
    cx, cy, R, w, ph = st['orbit']; rh = st['r'] * 0.85 + 5.0
    for j in range(n):
        rot = np.arctan2(VY[:, j], VX[:, j])
        dsun = np.hypot(X[:, j] - cx, Y[:, j] - cy)
        ts = np.nonzero(alive[:, j] & (np.abs(dsun - R) < rh + 16))[0]
        if len(ts) == 0: continue
        ang = ph + w * (Ls[:, None] + ts[None, :]) * S.DT
        sx = cx + np.cos(ang) * R; sy = cy + np.sin(ang) * R
        d = _seg_dist(X[ts, j][None, :], Y[ts, j][None, :], rot[ts][None, :], sx, sy)
        kill = d < rh
        out[:, j] = np.where(kill.any(1), ts[np.argmax(kill, 1)], 10**9)
    return out


def cyc(v):
    n = len(v)
    if v.all(): return n, 0
    k = int(np.argmin(v)); vv = np.roll(v, -k); best = cur = 0; bs = 0
    for i, x in enumerate(vv):
        cur = cur + 1 if x else 0
        if cur > best: best = cur; bs = (i - cur + 1 + k) % n
    return best, bs


def evaluate(lay, top=3):
    st = lay['storm'][0]; sun = lay['sun'][0]
    per = int(round(2 * np.pi / abs(st['orbit'][3]) * 60)); Ls = np.arange(0, per, 2)
    F = int(round(lay['fuel'] * 60)); lens = np.array(sorted(set(list(range(0, F + 1, NS)) + [F])))
    X, Y, VX, VY, alive, o = traj(lay, lens)
    arr = arrival(X, Y, alive, 2)
    dt = storm_die(X, Y, VX, VY, alive, st, Ls)
    Xo, Yo, _, _, ao, _ = traj(lay, lens, grav=False, fly=600)
    reach_off = (arrival(Xo, Yo, ao, step=3) < 10**9).any(1)
    ok = (CX > 60) & (CX < 1092) & (CY > 60) & (CY < 580) & ~((CX < 400) & (CY < 130)) & ~((CX > 640) & (CY > 440))
    ok &= np.hypot(CX - sun['p'][0], CY - sun['p'][1]) > 180
    ok &= np.hypot(CX - lay['ship'][0], CY - lay['ship'][1]) > 250
    ok &= ~reach_off & (arr[:, 0] == 10**9)
    res = []
    for c in np.nonzero(ok)[0]:
        if (arr[c] == 10**9).all(): continue
        W = arr[c][None, :] < dt
        if W[Ls < 30].any(): continue
        cnt = np.zeros(len(Ls), int); run = np.zeros(len(Ls), bool)
        for j in range(len(lens)):
            cnt = np.where(W[:, j], cnt + 1, 0); run |= cnt >= 15
        good = run | W[:, -1]
        w, s = cyc(good)
        if w * 2 < 60: continue
        gap, gs = cyc(~W.any(1))
        if gap * 2 < 36: continue
        fh = W[:, -1].mean()
        if fh > HOLDMAX: continue
        wj = np.nonzero(W.any(0))[0]
        if len(wj) > 0.85 * len(lens): continue
        res.append((int(w * 2), int(gap * 2), int(s * 2), [int(CX[c]), int(CY[c])], round(float(fh), 2), int(len(wj)), per))
    res.sort(key=lambda r: -min(r[0], 180) * 10 - r[5])
    return res[:top]


def gen(rng):
    while True:
        px = rng.uniform(470, 720); py = rng.uniform(200, 440)
        sx = rng.uniform(80, 360); sy = rng.uniform(130, 560)
        if sx < 380 and sy < 130: continue
        if np.hypot(px - sx, py - sy) < 300: continue
        ang = np.arctan2(py - sy, px - sx) + np.radians(rng.uniform(-70, 70))
        sp = rng.uniform(40, 170)
        R = round(rng.uniform(150, 260)); w = round(rng.choice([-1, 1]) * rng.uniform(0.4, 0.9), 2)
        return dict(ship=(round(sx), round(sy)), v0=(round(np.cos(ang) * sp), round(np.sin(ang) * sp)),
                    vmax=VMAX, fuel=round(rng.uniform(0.8, 2.2), 2),
                    sun=[dict(p=(round(px), round(py)), period=0.0, on=1.2, phase=0.0)],
                    storm=[dict(orbit=(round(px), round(py), R, w, round(rng.uniform(-3.14, 3.14), 2)), r=40)])


if __name__ == '__main__':
    if len(sys.argv) > 4: HOLDMAX = float(sys.argv[4])
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); out = sys.argv[3] if len(sys.argv) > 3 else None
    rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = gen(rng); r = evaluate(lay)
        if r:
            line = json.dumps(dict(lay=lay, best=r))
            print('HIT', line, flush=True)
            if out:
                with open(out, 'a') as fh: fh.write(line + '\n')
    print('done', cnt, round(time.time() - t0, 1), 's')
