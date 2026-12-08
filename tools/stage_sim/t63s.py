# T63 Stage 35(큰 맵) 배치 탐색 1: 요정 급유 궤도(왼쪽) -> 태양 스침(가운데, 영향권 안 겹침) -> Goal 칸(오른쪽 반).
# 입력 = 첫 추진 [0, B1] x 둘째 [A2, A2 + len2](999 = 끝까지 꾹). 모두 정지라 L = 0. 24px 칸, 반경 44.
# 거름: 방치·중력 끔으로 닿는 칸 제외, 능력 끔 WIN <= 5%, 태양 제거 WIN <= 10%, 태양 최근접 < GRAZE가 Goal 전 80%+,
#       꾹 WIN 키 비율 <= 0.3, WIN 이웃 실패에 CORONA, 도착 사용 연료 60~97% 절반 이상, 비행 <= 30초.
# python t63s.py <seed> <count> <out.jsonl> [W H]
import sys, json, time, numpy as np
import sim14 as S
CELL = 24; NA = 8; A2MAX = 560; GRAZE = 170; FLY = 1500; FMAX = 0.9
W_, H_ = 1728, 756


def setgrid(w, h):
    global W_, H_, CX, CY, NX, NY, GXY
    W_, H_ = w, h
    gx, gy = np.meshgrid(np.arange(0, w + 1, CELL), np.arange(0, h + 1, CELL))
    NX, NY = gx.shape[1], gx.shape[0]; CX = gx.ravel(); CY = gy.ravel()


setgrid(W_, H_)
OFF = [(i, j) for i in range(-2, 3) for j in range(-2, 3) if (i * i + j * j) * CELL * CELL < 44 ** 2 + 2 * CELL * CELL]


def grid(F):
    B = []; A = []; Ln = []
    for b in range(4, F + 1, max(2, F // 5)):
        for a in range(b + 20, A2MAX, NA):
            for l in sorted(set(list(range(4, F + 1, max(3, F // 6))) + [999])):
                B.append(b); A.append(a); Ln.append(l)
    return np.array(B), np.array(A), np.array(Ln)


def arrival(lay, B1, A2, Ln, fly=FLY, **kw):
    n = len(B1)
    o = S.run(lay, np.zeros(n, int), B1, L=0, A2=A2, B2=A2 + Ln, maxf=fly, trace=True, **kw)
    arr = np.full((len(CX), n), 10 ** 9); farr = np.zeros((len(CX), n), np.float32)
    sx, sy = lay['sun'][0]['p'] if lay.get('sun') else (-9999, -9999); tclose = np.full(n, 10 ** 9)
    T = len(o['tr']); dead = np.where(o['fr'] > 0, o['fr'] - 1, T); idx = np.arange(n)
    for t in range(0, T, 2):
        x, y = o['tr'][t][0], o['tr'][t][1]; a = t < dead
        if not a.any(): break
        tclose = np.where(a & (tclose == 10 ** 9) & (np.hypot(x - sx, y - sy) < GRAZE), t, tclose)
        fu = o['tr'][t][4]
        ci = np.rint(x / CELL).astype(int); cj = np.rint(y / CELL).astype(int)
        for di, dj in OFF:
            i = ci + di; j = cj + dj
            m = a & (i >= 0) & (i < NX) & (j >= 0) & (j < NY)
            if not m.any(): continue
            cc = j[m] * NX + i[m]; ii = idx[m]
            k = (CX[cc] - x[m]) ** 2 + (CY[cc] - y[m]) ** 2 < 44 ** 2
            cc = cc[k]; ii = ii[k]
            new = arr[cc, ii] > t
            arr[cc[new], ii[new]] = t; farr[cc[new], ii[new]] = fu[ii[new]]
    o['tr'] = None; o['tclose'] = tclose; o['farr'] = farr
    return arr, o


def a2run(W, B1, A2):
    best = 0; nb = 0
    for b in np.unique(B1[W]):
        a = np.unique(A2[W & (B1 == b)]); cur = 1; bb = 1
        for i in range(1, len(a)):
            cur = cur + 1 if a[i] - a[i - 1] == NA else 1; bb = max(bb, cur)
        best = max(best, bb * NA); nb += 1
    return best, nb


def evaluate(lay, top=4, extra=None):
    F = int(round(lay['fuel'] * 60)); B1, A2, Ln = grid(F)
    arr, o = arrival(lay, B1, A2, Ln)
    reach = arr < 10 ** 9
    if not reach.any(): return []
    sun = lay['sun'][0]; spr = lay['planets'][0]['p']
    ok = (CX > 60) & (CX < W_ - 60) & (CY > 60) & (CY < H_ - 60) & (CX > sun['p'][0])
    ok &= np.hypot(CX - sun['p'][0], CY - sun['p'][1]) > 160
    ok &= reach.sum(1) >= 20
    if not ok.any(): return []
    idle, _ = arrival(lay, np.array([0]), np.array([99999]), np.array([1]))
    nog, _ = arrival(lay, np.array([F]), np.array([99999]), np.array([1]), grav=False)
    ok &= (idle[:, 0] == 10 ** 9) & (nog[:, 0] == 10 ** 9)
    if not ok.any(): return []
    off_n = (arrival(lay, B1, A2, Ln, ability_on=False)[0] < 10 ** 9).sum(1)
    soff = (arrival(dict(lay, sun=[dict(sun, item='gravity_off')]), B1, A2, Ln)[0] < 10 ** 9).sum(1)
    R = o['res']; res = []
    for c in np.nonzero(ok)[0]:
        W = reach[c]; nw = int(W.sum())
        if off_n[c] > 0.05 * nw or soff[c] > 0.1 * nw: continue
        if (o['tclose'][W] < arr[c][W]).mean() < 0.8: continue
        if arr[c][W].max() > 1800: continue
        used = 1 - o['farr'][c][W] / lay['fuel']
        if ((used >= 0.6) & (used <= 0.97)).mean() < 0.5: continue
        hold = W & (Ln == 999); key = B1 * 100000 + A2; wk = np.unique(key[W])
        hf = np.mean([(hold & (key == k)).any() for k in wk])
        if hf > 0.3: continue
        nb = np.isin(key, wk) & ~W
        if not (R[nb] == 10).any(): continue
        run, nbk = a2run(W, B1, A2)
        res.append(dict(G=[int(CX[c]), int(CY[c])], nwin=nw, mlen=round(nw / max(1, len(wk)), 2), a2run=run, nb=nbk, hold=round(float(hf), 2), off=int(off_n[c]),
                        soff=int(soff[c]), cor=int((R[nb] == 10).sum()), tmax=int(arr[c][W].max())))
    res.sort(key=lambda r: -(min(r['a2run'], 120) + 10 * r['nb'] + min(r['nwin'], 200) / 4))
    return res[:top]


def gen(rng):
    while True:
        cls = int(rng.choice([1, 2])); b, rr, s, md = S.PLANET[cls]
        px = rng.uniform(220, 520); py = rng.uniform(220, H_ - 220)
        fan = float(rng.choice([90, 270]))
        r0 = rng.uniform(b + 70, rr - 10); th = np.radians(fan + rng.uniform(-30, 30))
        sx = px + np.cos(th) * r0; sy = py + np.sin(th) * r0
        v = np.sqrt(s / r0) * rng.uniform(0.5, 0.95); sg = rng.choice([-1, 1])
        vx = -np.sin(th) * v * sg; vy = np.cos(th) * v * sg
        d = rng.uniform(rr + 345, rr + 400); ang = np.radians(rng.uniform(-35, 35))
        ux = px + np.cos(ang) * d; uy = py + np.sin(ang) * d
        if not (150 < uy < H_ - 150 and ux < W_ - 420): continue
        if not (60 < sx < W_ - 60 and 60 < sy < H_ - 60): continue
        if sx < 370 and sy < 130: continue
        return dict(ship=(round(sx), round(sy)), v0=(round(vx), round(vy)), fuel=round(rng.uniform(0.35, FMAX), 2), vmax=600.0,
                    wb=(0, 0, W_, H_), planets=[dict(p=(round(px), round(py)), cls=cls, ab='sprite', fan=fan)],
                    sun=[dict(p=(round(ux), round(uy)), period=0.0, on=1.2, phase=0.0)])


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); out = sys.argv[3]
    if len(sys.argv) > 5: setgrid(int(sys.argv[4]), int(sys.argv[5]))
    rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = gen(rng); r = evaluate(lay)
        if r:
            line = json.dumps(dict(lay=lay, best=r))
            print('HIT', line, flush=True)
            with open(out, 'a') as fh: fh.write(line + '\n')
        if time.time() - t0 > 250: break
    print('done', i + 1, round(time.time() - t0, 1), 's', flush=True)
