# T79 Stage 45(큰 맵 1400×756) 구간 2 Goal 칸 지도: 구간 1(t79a: 띠 → 길) 출구 E 뒤에 FRB 행성 + 충전 정거장 + Goal 칸.
#  계획 = 출발 L(위상 트릭: FRB phase = L/60, L 0 출발) × 길 위 밀기 N1(탑승 프레임부터) × 정거장 뒤 밀기 N2(충전 프레임부터, 두 번 돌림).
#  좋은 L = 그 L에서 WIN 계획 ≥ KMIN. 칸 점수 = 좋은 L 원형 연속 × LST(60~LMAX만).
#  제외 칸 = 방치(모든 L, 2칸 팽창) · 돌풍 끔(GOK개 넘는 계획) · 띠 끔·길 끔(L 5개 × 모든 계획)이 지나는 칸. 정거장 끔·아이템은 남은 칸에만.
#  출력 = 칸마다 기본 창, 정거장 끔 창, 약화 창, 역중력 창(+ 방치 WIN). 지름길 = 약화 또는 역중력 창 ≥ 2 × 기본 또는 방치 WIN.
#  사용: python t79g.py <seed> <수>
import os, sys, json, time, numpy as np
from sim18 import run
from t79a import seg1, G0

C = 24; NX, NY = 58, 31; LST = 6; KMIN = int(os.environ.get('KMIN', 3)); LMAX = int(os.environ.get('LMAX', 132))
GOK = int(os.environ.get('GOK', 2)); GMIN = 160
BF = 111  # 탑승 프레임(L 0 출발, t79a)


def BAD(cx, cy):
    x = cx*C + 12; y = cy*C + 12
    return y < 60 or y > 700 or x > 1350 or x < 700


def plans(NF, n1s, n2s):
    P = [(a, b) for a in n1s for b in n2s if a + b <= NF + int(NF*0.3) + 1]
    return np.array(P)


def visits(lay, Ls, P, maxf=1100, item=None, **kw):
    pl0 = lay['planets'][0]; out = []
    for L in Ls:
        l2 = dict(lay, G=None, star=None, planets=[dict(pl0, phase=L/60.0, **({'item': item} if item else {}))] + lay['planets'][1:])
        n = len(P); A = np.full(n, BF); B = BF + P[:, 0]
        o1 = run(l2, A, B, L=0, maxf=maxf, **kw)
        cf = o1['charge_f']; A2 = np.where(cf >= 0, cf + 1, 10**6); B2 = A2 + P[:, 1]
        o = run(l2, A, B, L=0, A2=A2, B2=B2, maxf=maxf, trace=True, **kw)
        V = np.zeros((n, NX*NY), bool); dead = o['fr']
        for k, (x, y, *_) in enumerate(o['tr']):
            alive = (dead == 0) | (k < dead - 1)
            ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C)
            idx = np.where(ins)[0]
            V[idx, (y[idx] // C).astype(int)*NX + (x[idx] // C).astype(int)] = True
        out.append(V)
    return np.array(out)


def lwin(M):
    good = M.sum(1) >= KMIN  # (L, cell)
    g2 = np.concatenate([good, good]); best = np.zeros(M.shape[2], int); r = np.zeros(M.shape[2], int)
    for i in range(len(g2)):
        r = np.where(g2[i], r + 1, 0); best = np.maximum(best, r)
    return np.minimum(best, len(good))*LST


def dil(e):
    e = e.reshape(NY, NX); d = e.copy()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d |= np.roll(np.roll(e, dy, 0), dx, 1)
    return d.ravel()


def rand_lay(rng):
    E = (round(rng.uniform(720, 1000)), round(rng.uniform(140, 480))); ang = round(rng.uniform(-40, 130))
    fuel = float(rng.choice([0.6, 0.8, 1.0]))
    lay = seg1(E, ang, fuel)
    o = run(lay, [BF], [BF + int(rng.integers(0, int(fuel*60) + 1))], maxf=900, trace=True)
    ef = int(o['exit_f'][0]); dead = int(o['fr'][0]) or 900
    if ef < 0: return None
    k = ef + int(rng.integers(30, 150)); kc = ef + int(rng.integers(8, 200))
    if k >= dead - 5 or kc >= dead - 3: return None
    x, y, vx, vy, _ = o['tr'][k]; s = np.hypot(vx[0], vy[0]); d = rng.uniform(40, 120)*rng.choice([-1, 1])
    px = x[0] - vy[0]/s*d; py = y[0] + vx[0]/s*d
    if not (650 < px < 1300 and 100 < py < 660): return None
    cx, cy = o['tr'][kc][0][0], o['tr'][kc][1][0]
    if not (600 < cx < 1350 and 60 < cy < 700) or np.hypot(cx - px, cy - py) < 120: return None
    lay['planets'] = [dict(p=(round(px), round(py)), cls=int(rng.integers(0, 3)), ab='frb', phase=0.0)]
    lay['charger'] = [(round(cx), round(cy))]
    return lay


def cells(lay):
    NF = int(round(lay['fuel']*60)); Ls = np.arange(0, 180, LST)
    P = plans(NF, np.arange(0, NF + 1, 6), np.arange(0, int(NF*0.3) + 1, 3))
    M = visits(lay, Ls, P)
    excl = dil(M[:, (P[:, 0] == 0) & (P[:, 1] == 0), :].any((0, 1)))
    excl |= visits(lay, [0], P, item='ability_off')[0].sum(0) > GOK
    excl |= visits(lay, Ls[::5], P, wind_on=False).any((0, 1))  # 띠 끔(모든 계획)
    excl |= visits(lay, Ls[::5], P, rail_on=False).any((0, 1))  # 길 끔
    best = lwin(M); px, py = lay['planets'][0]['p']
    for c in range(NX*NY):
        if excl[c] or BAD(c % NX, c // NX) or best[c] > LMAX or np.hypot((c % NX)*C+12-px, (c//NX)*C+12-py) < GMIN: best[c] = 0
    if not (best >= 60).any(): return best, None
    ex = {}
    for nm, it, kw in (('정거장 끔', None, dict(charger_on=False)), ('약화', 'gravity_down', {}), ('역중력', 'gravity_invert', {})):
        Mi = visits(lay, Ls, P, item=it, **kw); ex[nm] = (lwin(Mi), Mi[:, (P[:, 0] == 0) & (P[:, 1] == 0), :].any((0, 1)))
    return best, ex


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay(rng)
        if lay is None: continue
        best, ex = cells(lay)
        if ex is None: continue
        cw, _ = ex['정거장 끔']; dw, di = ex['약화']; iw, ii = ex['역중력']
        ok = (best >= 60) & (cw <= best//2) & ((dw >= 2*best) | di | (iw >= 2*best) | ii)
        if os.environ.get('DIAG'): print('diag', int((best >= 60).sum()), int(((best >= 60) & (cw <= best//2)).sum()), int(((best >= 60) & ((dw >= 2*best) | di | (iw >= 2*best) | ii)).sum()), flush=True)
        if ok.any():
            top = np.argsort(-(best*ok))[:4]
            print(int(best[top[0]]), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c]), int(cw[c]), int(dw[c]), bool(di[c]), int(iw[c]), bool(ii[c])) for c in top if ok[c]],
                  json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
