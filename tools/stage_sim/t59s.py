# T59 Stage 31(태양 입문) 배치 탐색. 태양 하나 + 출발 + Goal 칸(24px).
# 태양은 정지 → 길이 j의 궤적은 출발 L과 무관(시간만 밀림). 코로나 플레어만 L에 따라 죽인다:
#   잔잔(반경 100) 궤적을 한 번 구하고, 각 L에서 d(t) < corona_r(L+t)인 첫 t = 죽는 때.
# 칸 c WIN(L, j) = 도착 t(c, j) < 죽는 t(L, j). good L = 길이 연속 15칸(step 2 = 30프레임) 또는 끝까지 꾹 WIN.
# 거름: 방치(j=0) WIN 없음, 중력 끔으로 닿는 칸 제외, 순환 최장 good 창, anyWIN 없는 틈 ≥ 36.
# python t59s.py <seed> <count> [out.jsonl]
import sys, json, time, numpy as np
import sim14 as S
from sim9 import _seg_dist
CELL = 24; NS = 2; PER = 240; HOLDMAX = 1.0; VCAP = 380; VMAX = 410.0; MINJ = 0; FU0 = 0.7; FU1 = 1.5
GX, GY = np.meshgrid(np.arange(0, 1153, CELL), np.arange(0, 649, CELL))
CX = GX.ravel().astype(np.float32); CY = GY.ravel().astype(np.float32)


def rk(sun):
    return np.array([S.corona_r(sun, k) for k in range(PER)])


def traj(lay, lens, fly=900, **kw):
    n = len(lens)
    o = S.run(lay, np.zeros(n, int), lens, L=0, maxf=fly, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    VX = np.array([t[2] for t in o['tr']]); VY = np.array([t[3] for t in o['tr']])
    T = len(X); alive = np.arange(T)[:, None] < np.where(o['fr'] > 0, o['fr'] - 1, T)[None, :]
    return X, Y, VX, VY, alive, o


def arrival(X, Y, alive, step=2):
    T, n = X.shape; arr = np.full((len(CX), n), 10**9)
    for t in range(0, T, step):
        a = alive[t]
        if not a.any(): break
        d = (CX[:, None] - X[t][None, :].astype(np.float32))**2 + (CY[:, None] - Y[t][None, :].astype(np.float32))**2
        hit = (d < 44.0**2) & a[None, :] & (arr == 10**9)
        arr[hit] = t
    return arr


def die_t(X, Y, VX, VY, alive, sun, R):
    T, n = X.shape; out = np.full((PER, n), 10**9)
    sx, sy = sun['p']
    for j in range(n):
        rot = np.arctan2(VY[:, j], VX[:, j])
        d = _seg_dist(X[:, j], Y[:, j], rot, sx, sy)
        ts = np.nonzero(alive[:, j] & (d < R.max()))[0]
        if len(ts) == 0: continue
        Ls = np.arange(PER)
        kill = d[ts][None, :] < R[(Ls[:, None] + ts[None, :]) % PER]
        first = np.where(kill.any(1), ts[np.argmax(kill, 1)], 10**9)
        out[:, j] = first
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
    sun = lay['sun'][0]; R = rk(sun)
    F = int(round(lay['fuel'] * 60)); lens = np.array(sorted(set(list(range(0, F + 1, NS)) + [F])))
    X, Y, VX, VY, alive, o = traj(lay, lens)
    arr = arrival(X, Y, alive)                       # (cells, n)
    dt = die_t(X, Y, VX, VY, alive, sun, R)          # (PER, n)
    Xo, Yo, _, _, ao, _ = traj(lay, lens, grav=False, fly=600)
    reach_off = (arrival(Xo, Yo, ao, step=3) < 10**9).any(1)
    PK = np.maximum.accumulate(np.hypot(VX, VY), axis=0); T = len(PK)
    ok = (CX > 60) & (CX < 1092) & (CY > 60) & (CY < 580) & ~((CX < 400) & (CY < 120)) & ~((CX > 640) & (CY > 440))
    ok &= np.hypot(CX - sun['p'][0], CY - sun['p'][1]) > 200
    ok &= np.hypot(CX - lay['ship'][0], CY - lay['ship'][1]) > 250
    ok &= ~reach_off & (arr[:, 0] == 10**9)
    res = []
    for c in np.nonzero(ok)[0]:
        if (arr[c] == 10**9).all(): continue
        W = arr[c][None, :] < dt                     # (PER, n)
        cnt = np.zeros(PER, int); run = np.zeros(PER, bool)
        for j in range(len(lens)):
            cnt = np.where(W[:, j], cnt + 1, 0); run |= cnt >= 15
        good = run | W[:, -1]
        w, s = cyc(good)
        if w < 60: continue
        gap, gs = cyc(~W.any(1))
        if gap < 36: continue
        frac_hold = W[:, -1].mean()
        if frac_hold > HOLDMAX: continue
        wj = np.nonzero(W.any(0))[0]
        if len(wj) > 0.85 * len(lens) or len(wj) < MINJ: continue
        pk = max(PK[min(arr[c, j], T - 1), j] for j in wj)
        if pk > VCAP: continue
        res.append((int(w), int(gap), int(s), int(gs), [int(CX[c]), int(CY[c])], round(float(frac_hold), 2),
                    int(W.any(0).sum())))
    res.sort(key=lambda r: -min(r[0], 140) * 10 - r[6])
    return res[:top]


def gen(rng):
    while True:
        px = rng.uniform(470, 720); py = rng.uniform(200, 440)
        sx = rng.uniform(80, 330); sy = rng.uniform(130, 560)
        if sx < 380 and sy < 110: continue
        if np.hypot(px - sx, py - sy) < 300: continue
        ang = np.arctan2(py - sy, px - sx) + np.radians(rng.uniform(-70, 70))
        sp = rng.uniform(40, 170)
        return dict(ship=(round(sx), round(sy)), v0=(round(np.cos(ang) * sp), round(np.sin(ang) * sp)),
                    vmax=VMAX, fuel=round(rng.uniform(FU0, FU1), 2), sun=[dict(p=(round(px), round(py)), period=4.0, on=1.2, phase=0.0)])


if __name__ == '__main__':
    if len(sys.argv) > 4: HOLDMAX = float(sys.argv[4])
    if len(sys.argv) > 6: FU0 = float(sys.argv[5]); FU1 = float(sys.argv[6])
    if len(sys.argv) > 8: MINJ = int(sys.argv[8])
    if len(sys.argv) > 7: VMAX = float(sys.argv[7]); VCAP = VMAX - 30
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
