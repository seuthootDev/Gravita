# T61 배치 탐색 2: t61s + 태양 아이템 지름길을 처음부터 거른다. 폭풍 1~2개(같은 궤도, 위상 반대).
# 칸마다 기본(아이템 없음)과 태양 중력 강화·약화의 (창, 길이 폭)을 구하고,
#   기본: t61s 거름(방치 0, 중력 끔 못 닿음, L<30 WIN 0, 창 60 ~ 0.6*주기, 틈 ≥ 36, 꾹 WIN ≤ 0.3, 길이 폭 ≤ 85%)
#   아이템: 창 ≥ 60 이고 (창 ≥ 2 × 기본 창 또는 길이 폭 ≥ 2 × 기본 길이 폭).
# python t61s2.py <seed> <count> <out.jsonl> [nstorm(0=무작위)]
import sys, json, time, numpy as np
from t61s import traj, arrival, cyc, CX, CY, VMAX
from sim9 import _seg_dist
import sim14 as S
NS = 2


def storm_die_multi(X, Y, VX, VY, alive, storms, Ls):
    out = None
    for st in storms:
        T, n = X.shape; o = np.full((len(Ls), n), 10**9)
        cx, cy, R, w, ph = st['orbit']; rh = st['r'] * 0.85 + 5.0
        for j in range(n):
            rot = np.arctan2(VY[:, j], VX[:, j])
            ts = np.nonzero(alive[:, j] & (np.abs(np.hypot(X[:, j] - cx, Y[:, j] - cy) - R) < rh + 16))[0]
            if len(ts) == 0: continue
            ang = ph + w * (Ls[:, None] + ts[None, :]) * S.DT
            d = _seg_dist(X[ts, j][None, :], Y[ts, j][None, :], rot[ts][None, :], cx + np.cos(ang) * R, cy + np.sin(ang) * R)
            k = d < rh
            o[:, j] = np.where(k.any(1), ts[np.argmax(k, 1)], 10**9)
        out = o if out is None else np.minimum(out, o)
    return out


def cell_stats(W):
    cnt = np.zeros(W.shape[0], int); run = np.zeros(W.shape[0], bool)
    for j in range(W.shape[1]):
        cnt = np.where(W[:, j], cnt + 1, 0); run |= cnt >= 15
    good = run | W[:, -1]
    w, s = cyc(good)
    return w * 2, int(W.sum(1).max()) * NS, s * 2


def evaluate(lay, top=3):
    storms = lay['storm']; sun = lay['sun'][0]
    per = int(round(2 * np.pi / abs(storms[0]['orbit'][3]) * 60)); Ls = np.arange(0, per, 2)
    F = int(round(lay['fuel'] * 60)); lens = np.array(sorted(set(list(range(0, F + 1, NS)) + [F])))
    V = {}
    for it in (None, 'gravity_up', 'gravity_down'):
        l2 = dict(lay, sun=[dict(sun, item=it)])
        X, Y, VX, VY, alive, o = traj(l2, lens)
        V[it] = (arrival(X, Y, alive, 2), storm_die_multi(X, Y, VX, VY, alive, storms, Ls))
    Xo, Yo, _, _, ao, _ = traj(lay, lens, grav=False, fly=600)
    reach_off = (arrival(Xo, Yo, ao, step=3) < 10**9).any(1)
    arr, dt = V[None]
    ok = (CX > 60) & (CX < 1092) & (CY > 60) & (CY < 580) & ~((CX < 400) & (CY < 130)) & ~((CX > 640) & (CY > 440))
    ok &= np.hypot(CX - sun['p'][0], CY - sun['p'][1]) > 180
    ok &= np.hypot(CX - lay['ship'][0], CY - lay['ship'][1]) > 250
    ok &= ~reach_off & (arr[:, 0] == 10**9)
    res = []
    for c in np.nonzero(ok)[0]:
        if (arr[c] == 10**9).all(): continue
        W = arr[c][None, :] < dt
        if W[Ls < 30].any(): continue
        bw, bl, bs = cell_stats(W)
        if bw < 60 or bw > 0.6 * per: continue
        gap, _ = cyc(~W.any(1))
        if gap * 2 < 36 or W[:, -1].mean() > 0.3: continue
        if W.any(0).sum() > 0.85 * len(lens): continue
        best = None
        for it in ('gravity_up', 'gravity_down'):
            ai, di = V[it]
            if (ai[c] == 10**9).all(): continue
            Wi = ai[c][None, :] < di
            iw, il, _ = cell_stats(Wi)
            r = max(iw / bw, il / max(bl, 1))
            if iw >= 60 and r >= 2 and (best is None or r > best[1]): best = (it, round(r, 2), iw, il)
        if best is None: continue
        res.append(dict(G=[int(CX[c]), int(CY[c])], base=(bw, bl, bs), item=best, per=per, hold=round(float(W[:, -1].mean()), 2)))
    res.sort(key=lambda r: -min(r['base'][0], 200) - 20 * min(r['item'][1], 4))
    return res[:top]


def gen(rng, nst):
    while True:
        px = rng.uniform(470, 720); py = rng.uniform(200, 440)
        sx = rng.uniform(80, 360); sy = rng.uniform(130, 560)
        if sx < 380 and sy < 130: continue
        if np.hypot(px - sx, py - sy) < 300: continue
        ang = np.arctan2(py - sy, px - sx) + np.radians(rng.uniform(-70, 70))
        sp = rng.uniform(40, 170)
        R = round(rng.uniform(150, 260)); w = round(rng.choice([-1, 1]) * rng.uniform(0.4, 0.9), 2)
        ph = round(rng.uniform(-3.14, 3.14), 2); n = nst or int(rng.integers(1, 3))
        storms = [dict(orbit=(round(px), round(py), R, w, round(ph + k * np.pi, 2)), r=40) for k in range(n)]
        return dict(ship=(round(sx), round(sy)), v0=(round(np.cos(ang) * sp), round(np.sin(ang) * sp)),
                    vmax=VMAX, fuel=round(rng.uniform(0.8, 2.2), 2),
                    sun=[dict(p=(round(px), round(py)), period=0.0, on=1.2, phase=0.0)], storm=storms)


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); out = sys.argv[3]; nst = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = gen(rng, nst); r = evaluate(lay)
        if r:
            line = json.dumps(dict(lay=lay, best=r))
            print('HIT', line, flush=True)
            with open(out, 'a') as fh: fh.write(line + '\n')
    print('done', cnt, round(time.time() - t0, 1), 's')
