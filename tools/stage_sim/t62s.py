# T62 Stage 34(요정 급유 -> 태양 스침) 배치 탐색. 요정 행성(부채꼴 아래) + 부채꼴 안 묶인 궤도 출발(탱크 작게)
# + 태양(정지, 플레어 끔 = 코로나 늘 100) + Goal 칸(24px). 모두 정지 -> L = 0.
# 입력 = 첫 추진 [0, B1] x 둘째 추진 [A2, A2 + len2] (len2 = 999 = 끝까지 꾹).
# 칸 c WIN = 살아 있는 동안 칸 반경 44 안에 든 첫 시각 존재(t60s.arrival 재사용).
# 거름: 방치·중력 끔으로 닿는 칸 제외, 능력 끔(급유 없음) WIN <= 5%, 태양 제거 WIN 0, 꾹 WIN 비율 <= 0.3,
#       WIN 근처(같은 B1·A2, 다른 길이) 실패에 CORONA 존재.
# python t62s.py <seed> <count> [out.jsonl]
import sys, json, time, numpy as np
import sim14 as S
from t60s import CX, CY, arrival as _arr
FLY = 1200; NA = 8; A2MAX = 560; GRAZE = 170


def grid(F):
    B = []; A = []; Ln = []
    for b in range(4, F + 1, max(2, F // 5)):
        for a in range(b + 20, A2MAX, NA):
            for l in sorted(set(list(range(4, F + 1, max(3, F // 6))) + [999])):
                B.append(b); A.append(a); Ln.append(l)
    return np.array(B), np.array(A), np.array(Ln)


def arrival(lay, B1, A2, Ln, **kw):
    n = len(B1)
    o = S.run(lay, np.zeros(n, int), B1, L=0, A2=A2, B2=A2 + Ln, maxf=FLY, trace=True, **kw)
    # t60s.arrival 은 B2 = 끝까지 꾹 고정이라 여기서 같은 셀 판정을 다시 한다
    from t60s import OFF, NX, NY, CELL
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


def evaluate(lay, top=3):
    F = int(round(lay['fuel'] * 60)); B1, A2, Ln = grid(F)
    arr, o = arrival(lay, B1, A2, Ln)
    reach = arr < 10 ** 9
    if not reach.any(): return []
    sun = lay['sun'][0]; spr = lay['planets'][0]['p']
    off_n = (arrival(lay, B1, A2, Ln, ability_on=False)[0] < 10 ** 9).sum(1)
    soff = (arrival(dict(lay, sun=[dict(sun, item='gravity_off')]), B1, A2, Ln)[0] < 10 ** 9).sum(1)
    idle, _ = arrival(lay, np.array([0]), np.array([99999]), np.array([1]))
    nog, _ = arrival(lay, np.array([F]), np.array([99999]), np.array([1]), grav=False)
    ok = (CX > 50) & (CX < 1100) & (CY > 50) & (CY < 600) & ~((CX < 420) & (CY < 120)) & ~((CX > 640) & (CY > 440))
    ok &= (np.hypot(CX - spr[0], CY - spr[1]) > 130) & (np.hypot(CX - sun['p'][0], CY - sun['p'][1]) > 150)
    ok &= np.hypot(CX - lay['ship'][0], CY - lay['ship'][1]) > 200
    ok &= (idle[:, 0] == 10 ** 9) & (nog[:, 0] == 10 ** 9)
    R = o['res']; res = []
    for c in np.nonzero(ok & reach.any(1))[0]:
        W = reach[c]; nw = int(W.sum())
        if nw < 20 or off_n[c] > 0.05 * nw or soff[c] > 0.1 * nw: continue
        if (o['tclose'][W] < arr[c][W]).mean() < 0.8: continue
        used = 1 - o['farr'][c][W] / lay['fuel']
        if ((used >= 0.6) & (used <= 0.97)).mean() < 0.5: continue
        hold = W & (Ln == 999)
        key = B1 * 100000 + A2
        wk = np.unique(key[W])
        if np.mean([(hold & (key == k)).any() for k in wk]) > 0.3: continue
        nb = np.isin(key, wk) & ~W
        if not (R[nb] == 10).any(): continue
        # 판단 ②: (B1, A2)마다 WIN 길이 집합이 전부가 아님
        part = np.mean([W[key == k].sum() < 6 for k in wk])
        a2s = {}
        for b in np.unique(B1[W]):
            a = np.unique(A2[W & (B1 == b)]); best = cur = 1
            for i in range(1, len(a)):
                cur = cur + 1 if a[i] - a[i - 1] == NA else 1; best = max(best, cur)
            a2s[int(b)] = best * NA
        res.append(dict(G=[int(CX[c]), int(CY[c])], nwin=nw, a2run=max(a2s.values()), nb=len(a2s), part=round(float(part), 2),
                        hold=int(hold.sum()), off=int(off_n[c]), cor=int((R[nb] == 10).sum()), heat=int((R[nb] == 8).sum())))
    res.sort(key=lambda r: -(min(r['a2run'], 120) + 10 * r['nb'] + 40 * r['part'] + min(r['nwin'], 200) / 4))
    return res[:top]


def gen(rng):
    while True:
        cls = int(rng.choice([1, 2])); b, rr, s, md = S.PLANET[cls]
        px = rng.uniform(170, 520); py = rng.uniform(140, 330)
        r0 = rng.uniform(b + 70, rr - 10); th = np.radians(90 + rng.uniform(-30, 30))
        sx = px + np.cos(th) * r0; sy = py + np.sin(th) * r0
        v = np.sqrt(s / r0) * rng.uniform(0.5, 0.95); sg = rng.choice([-1, 1])
        vx = -np.sin(th) * v * sg; vy = np.cos(th) * v * sg
        ux = rng.uniform(560, 1000); uy = rng.uniform(170, 480)
        if np.hypot(ux - px, uy - py) < 420: continue
        if not (40 < sx < 1110 and 40 < sy < 610): continue
        return dict(ship=(round(sx), round(sy)), v0=(round(vx), round(vy)), fuel=round(rng.uniform(0.3, 0.9), 2), vmax=600.0,
                    planets=[dict(p=(round(px), round(py)), cls=cls, ab='sprite', fan=90)],
                    sun=[dict(p=(round(ux), round(uy)), period=0.0, on=1.2, phase=0.0)])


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
