# T59 Stage 31 배치 + Goal + 별 동시 탐색(t59s 확장). 칸 c마다 W(L, j)(t59s와 같음)를 구한 뒤
#  기본 good L = (별 안 먹은 WIN) 길이 연속 30프레임 또는 꾹, 기본 창(순환 최장) ≥ 60, 꾹은 실패(HOLDMAX).
#  별 후보 = 가장 짧은 WIN 길이 몇 개의 궤적 위 점(10프레임 간격). 별 good L = 별 WIN 길이 연속 ≥ SRUN프레임.
#  별 창 ≥ 20, 별 창 ≤ 0.7 × 기본 창(근점이 더 가까운 길 = 플레어를 덜 견딤 → 출발 창이 좁다).
# python t59s2.py <seed> <count> <out> [fu0 fu1 vmax]
import sys, json, time, numpy as np
import t59s as B
from t59s import CX, CY, PER, traj, arrival, die_t, rk, cyc
SRUN = 10


def good_mat(W, need):
    cnt = np.zeros(W.shape[0], int); run = np.zeros(W.shape[0], bool)
    for j in range(W.shape[1]):
        cnt = np.where(W[:, j], cnt + 1, 0); run |= cnt >= need
    return run


def evaluate(lay):
    sun = lay['sun'][0]; R = rk(sun); F = int(round(lay['fuel'] * 60))
    lens = np.array(sorted(set(list(range(0, F + 1, 2)) + [F])))
    X, Y, VX, VY, alive, o = traj(lay, lens)
    arr = arrival(X, Y, alive); dt = die_t(X, Y, VX, VY, alive, sun, R)
    Xo, Yo, _, _, ao, _ = traj(lay, lens, grav=False, fly=600)
    reach_off = (arrival(Xo, Yo, ao, step=3) < 10**9).any(1)
    PK = np.maximum.accumulate(np.hypot(VX, VY), axis=0); T = len(PK)
    ok = (CX > 60) & (CX < 1092) & (CY > 60) & (CY < 580) & ~((CX < 400) & (CY < 120)) & ~((CX > 640) & (CY > 440))
    ok &= np.hypot(CX - sun['p'][0], CY - sun['p'][1]) > 200
    ok &= np.hypot(CX - lay['ship'][0], CY - lay['ship'][1]) > 250
    ok &= ~reach_off & (arr[:, 0] == 10**9)
    best = None
    for c in np.nonzero(ok)[0]:
        if (arr[c] == 10**9).all(): continue
        W = arr[c][None, :] < dt
        if W[:, -1].mean() > 0.05: continue
        wj = np.nonzero(W.any(0))[0]
        if len(wj) < 20: continue
        if max(PK[min(arr[c, j], T - 1), j] for j in wj) > B.VCAP: continue
        if cyc(good_mat(W, 15))[0] < 60: continue
        for j0 in list(wj[:3]) + list(wj[-3:]):
            for t in range(10, int(arr[c, j0]) - 10, 10):
                sx, sy = X[t, j0], Y[t, j0]
                if np.hypot(sx - CX[c], sy - CY[c]) < 70: continue
                if (sx < 400 and sy < 120) or (sx > 640 and sy > 440) or not (40 < sx < 1110 and 40 < sy < 610): continue
                d = (X - sx)**2 + (Y - sy)**2 < 34.0**2
                ts = np.where(d.any(0), np.argmax(d, 0), 10**9)
                got = (ts < arr[c]) & alive[np.minimum(ts, T - 1), np.arange(len(lens))]
                SW = W & got[None, :]; BW = W & ~got[None, :]
                ws, _ = cyc(good_mat(SW, SRUN // 2))
                wb, wbs = cyc(good_mat(BW, 15))
                if ws < 20 or wb < 60: continue
                if got[wj].sum() > 0.45 * len(wj): continue
                gap, gs = cyc(~W.any(1))
                if gap < 36: continue
                rec = dict(G=[int(CX[c]), int(CY[c])], star=[round(float(sx)), round(float(sy))], wb=int(wb), wbs=int(wbs),
                           ws=int(ws), gap=int(gap), gs=int(gs), nlen=int(len(wj)) * 2, starlen=int(got[wj].sum()) * 2)
                sc = min(wb, 150) + 2 * min(ws, 60) + len(wj)
                if best is None or sc > best[0]: best = (sc, rec)
    return best


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); out = sys.argv[3]
    if len(sys.argv) > 5: B.FU0 = float(sys.argv[4]); B.FU1 = float(sys.argv[5])
    if len(sys.argv) > 6: B.VMAX = float(sys.argv[6]); B.VCAP = B.VMAX - 30
    rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = B.gen(rng); r = evaluate(lay)
        if r:
            line = json.dumps(dict(lay=lay, sc=round(r[0], 1), **r[1]))
            print('HIT', line, flush=True)
            with open(out, 'a') as fh: fh.write(line + '\n')
    print('done', cnt, round(time.time() - t0, 1), 's')
