# T60 Stage 32(붉은 요정 입문) 배치 탐색. 요정 행성 하나(부채꼴 아래) + 출발 + Goal 칸(24px).
# 요정은 정지 → 출발 L 무관(L = 0). 입력 = 첫 추진 [0, B1] × 둘째 추진 [A2, 끝까지(연료 소진)].
# 칸 c WIN(B1, A2) = 살아 있는 동안 칸 반경 44 안에 든 첫 시각 존재. 능력 끔(급유·열 없음) 궤적도 같은 격자로 구해
# 그 칸에 WIN이 하나라도 있으면 버림. 방치(추진 없음)·중력 끔 직진으로 닿는 칸도 버림.
# 점수: WIN 수, B1 폭, 늦은 A2 쪽 실패가 HEAT인지.
# python t60s.py <seed> <count> [out.jsonl]
import sys, json, time, numpy as np
import sim14 as S
CELL = 24; NB = 2; NA = 6; A2MAX = 600; FLY = 1300
GX, GY = np.meshgrid(np.arange(0, 1153, CELL), np.arange(0, 649, CELL))
NX, NY = GX.shape[1], GX.shape[0]
CX = GX.ravel(); CY = GY.ravel()
OFF = [(i, j) for i in range(-2, 3) for j in range(-2, 3) if (i * i + j * j) * CELL * CELL < 44 ** 2 + 2 * CELL * CELL]


def grid(F):
    B = []; A = []
    for b in range(0, F + 1, NB):
        for a in range(b + NA, A2MAX, NA): B.append(b); A.append(a)
    return np.array(B), np.array(A)


def arrival(lay, B1, A2, **kw):
    n = len(B1)
    o = S.run(lay, np.zeros(n, int), B1, L=0, A2=A2, B2=np.full(n, 99999), maxf=FLY, trace=True, **kw)
    arr = np.full((len(CX), n), 10 ** 9)
    T = len(o['tr']); dead = np.where(o['fr'] > 0, o['fr'] - 1, T)
    idx = np.arange(n)
    for t in range(0, T, 2):
        x, y = o['tr'][t][0], o['tr'][t][1]; a = t < dead
        if not a.any(): break
        ci = np.rint(x / CELL).astype(int); cj = np.rint(y / CELL).astype(int)
        for di, dj in OFF:
            i = ci + di; j = cj + dj
            m = a & (i >= 0) & (i < NX) & (j >= 0) & (j < NY)
            if not m.any(): continue
            cc = j[m] * NX + i[m]; ii = idx[m]
            d2 = (CX[cc] - x[m]) ** 2 + (CY[cc] - y[m]) ** 2
            k = d2 < 44 ** 2
            cc = cc[k]; ii = ii[k]
            cur = arr[cc, ii]; arr[cc, ii] = np.minimum(cur, t)
    return arr, o


def evaluate(lay, top=3):
    F = int(round(lay['fuel'] * 60)); B1, A2 = grid(F)
    arr, o = arrival(lay, B1, A2)
    reach = (arr < 10 ** 9)
    if not reach.any(): return []
    arr_off, _ = arrival(lay, B1, A2, ability_on=False)
    off_n = (arr_off < 10 ** 9).sum(1)
    idle, _ = arrival(lay, np.array([0]), np.array([99999]))
    nog, _ = arrival(lay, np.array([F]), np.array([99999]), grav=False)
    p = lay['planets'][0]['p']
    ok = (CX > 50) & (CX < 1100) & (CY > 50) & (CY < 600) & ~((CX < 420) & (CY < 120)) & ~((CX > 640) & (CY > 440))
    ok &= np.hypot(CX - p[0], CY - p[1]) > 120
    ok &= np.hypot(CX - lay['ship'][0], CY - lay['ship'][1]) > 200
    ok &= (idle[:, 0] == 10 ** 9) & (nog[:, 0] == 10 ** 9)
    res = []; R = o['res']; spr = o['sprite_f']
    for c in np.nonzero(ok & reach.any(1))[0]:
        W = reach[c]
        if W.sum() < 20: continue
        if (spr[W] == 0).any(): continue
        if off_n[c] > 0.05 * W.sum(): continue
        bw = np.unique(B1[W])
        nb = (~W) & (np.abs(B1[:, None] - B1[W][None, :]).min(1) <= 4) & (np.abs(A2[:, None] - A2[W][None, :]).min(1) <= 30) if W.sum() < 3000 else ~W
        heat_late = float((R[nb] == 8).mean()) if nb.any() else 0.0
        ph = float(o['peak_heat'][W].max())
        if len(bw) * NB > 0.85 * F: continue
        runs_ = {}
        for bb in bw:
            a2 = A2[W & (B1 == bb)]; best = cur = 1
            for i in range(1, len(a2)):
                cur = cur + 1 if a2[i] - a2[i - 1] == NA else 1; best = max(best, cur)
            runs_[int(bb)] = best * NA
        gb = [bb for bb, r in runs_.items() if r >= 30]
        if len(gb) < 3: continue
        res.append(dict(G=[int(CX[c]), int(CY[c])], nwin=int(W.sum()), gb=[min(gb), max(gb), len(gb)], b0=runs_.get(0, 0),
                        a2run=max(runs_.values()), heat=round(heat_late, 2), ph=round(ph, 2), off=int(off_n[c])))
    res.sort(key=lambda r: -(10 * min(r['gb'][2], 10) + min(r['a2run'], 120) + 60 * r['heat'] - (40 if r['b0'] >= 30 else 0)))
    return res[:top]


def gen(rng):
    cls = int(rng.choice([1, 2])); b, rr, s, md = S.PLANET[cls]  # 묶인 궤도, 원점이 부채꼴 안, 탱크가 작다
    px = rng.uniform(380, 770); py = rng.uniform(150, 300)
    r0 = rng.uniform(b + 70, rr - 10); th = np.radians(90 + rng.uniform(-30, 30))
    sx = px + np.cos(th) * r0; sy = py + np.sin(th) * r0
    v = np.sqrt(s / r0) * rng.uniform(0.5, 0.95); sg = rng.choice([-1, 1])
    vx = -np.sin(th) * v * sg; vy = np.cos(th) * v * sg
    if not (40 < sx < 1110 and 40 < sy < 610): return gen(rng)
    return dict(ship=(round(sx), round(sy)), v0=(round(vx), round(vy)), fuel=round(rng.uniform(0.08, 0.3), 2),
                planets=[dict(p=(round(px), round(py)), cls=cls, ab='sprite', fan=90)])


if __name__ == '__main__':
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
