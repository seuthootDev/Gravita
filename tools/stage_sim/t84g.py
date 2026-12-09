# T84 Stage 49(자이언트 + 블루 제트, 같은 맵 두 행성, 정지 배치 + 주기 빔 240) Goal 칸 지도 = t82g 틀 + 지름길(중력 강화) 조건.
#  planets[0] = 자이언트(L = phase + L/60), planets[1] = 블루. 출발 L(0~239, 4프레임) × 추진 길이 N(출발과 동시, 3프레임).
#  칸 점수 = 기본 L 창(t82g의 "좋은 L"). 제외 칸 = 방치(2칸 팽창)·블루 끔(블루 행성 ability_off)에서 지나는 (L,N)이 기본의 BOFF(0.25)보다 많거나 끔 창 > 기본/2·창 > LMAX·BAD.
#  지름길: 상위 칸마다 강화(gravity_up)를 행성 0·1에 걸어 L 창과 꾹 비율을 잰다.
#   좋음 = 강화 창 ≥ min(240, 2 × 기본) 또는 강화 꾹 비율 = 1(기본 꾹 비율 ≤ 0.5) 또는 강화 무추진 WIN L 창 ≥ 60 — "판단 하나 사라짐".
#  사용: python t84g.py <seed> <수>   (env MINB 기본 60, NOSC=1 = 지름길 조건 없이 진단)
import os, sys, json, time, numpy as np
from t82g import visits, C, NX, NY, LST, NST, PER, BAD

FRAC = float(os.environ.get('FRAC', 0.85)); LMAX = int(os.environ.get('LMAX', 170)); BOFF = float(os.environ.get('BOFF', 0.25))


def dil(e, k):
    d = e.copy()
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            d |= np.roll(np.roll(e, dy, 0), dx, 1)
    return d


def window(M):
    """M[L, N, cell] → 칸마다 좋은 L 원형 연속(프레임), 좋은 L의 꾹 비율."""
    good = np.zeros((M.shape[0], M.shape[2]), bool)
    for i in range(M.shape[0]):
        r = np.zeros(M.shape[2], int); m = np.zeros(M.shape[2], int)
        for j in range(M.shape[1]):
            r = np.where(M[i, j], r + 1, 0); m = np.maximum(m, r)
        good[i] = ((m*NST >= 30) | M[i, -1]) & (M[i].mean(0) <= FRAC)
    g2 = np.concatenate([good, good]); best = np.zeros(M.shape[2], int); r = np.zeros(M.shape[2], int)
    for i in range(len(g2)):
        r = np.where(g2[i], r + 1, 0); best = np.maximum(best, r)
    hold = (M[:, -1, :] & good).sum(0)/np.maximum(1, good.sum(0))
    return np.minimum(best, M.shape[0])*LST, hold


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def cells(lay):
    NF = int(round(lay['fuel']*60)); Ls = np.arange(0, PER, LST); Ns = np.arange(0, NF + 1, NST)
    M = visits(lay, Ls, Ns)
    excl = dil(M[:, 0, :].any(0).reshape(NY, NX), 2)
    best, hold = window(M)
    Mo = visits(with_item(lay, 1, 'ability_off'), Ls, Ns); bo, _ = window(Mo)
    excl = excl.ravel() | (Mo.sum((0, 1)) > BOFF*M.sum((0, 1))) | (bo > best/2)
    for c in range(NX*NY):
        if excl[c] or BAD(c % NX, c // NX) or best[c] > LMAX: best[c] = 0
        for p in lay['planets']:
            if np.hypot((c % NX)*C+12-p['p'][0], (c//NX)*C+12-p['p'][1]) < 110: best[c] = 0
    return best, hold, Ls, Ns


def shortcut(lay, top, best, hold, Ls, Ns):
    out = {}
    for k in (0, 1):
        Mu = visits(with_item(lay, k, 'gravity_up'), Ls, Ns)
        bu, hu = window(Mu)
        g2 = np.concatenate([Mu[:, 0, :], Mu[:, 0, :]]); iu = np.zeros(Mu.shape[2], int); r = np.zeros(Mu.shape[2], int)
        for i in range(len(g2)):
            r = np.where(g2[i], r + 1, 0); iu = np.maximum(iu, r)
        iu = np.minimum(iu, Mu.shape[0])*LST  # 강화에서 무추진 WIN L 창(= 길이 판단 사라짐)
        for c in top:
            ok = (bu[c] >= min(240, 2*best[c])) or (hu[c] >= 0.99 and hold[c] <= 0.5) or iu[c] >= 60
            if ok: out.setdefault(int(c), []).append((k, int(bu[c]), round(float(hu[c]), 2), int(iu[c])))
    return out


def rand_lay(rng):
    """구조 생성: 자이언트(빔이 기준 경로를 가로지르게) → 기준 경로 옆에 블루(빔이 경로를 가로지르게)."""
    from sim19 import run
    from sim9 import PLANET
    sy = rng.uniform(160, 480); v = float(rng.choice([140, 180, 220, 260])); fuel = float(rng.choice([0.8, 1.0, 1.2]))
    gx = rng.uniform(320, 620)
    gi = dict(p=(round(gx), round(sy + rng.uniform(-120, 120))), cls=int(rng.integers(0, 3)), ab='giant', dir=0.0, phase=0.0)
    lay = dict(ship=(100, round(sy)), v0=(v, 0), fuel=fuel, planets=[gi])
    NF = int(round(fuel*60)); n = int(rng.integers(NF//4, NF))
    o = run(lay, [0], [n], L=0, maxf=900, trace=True, jet_on=False)
    P = np.array([(t[0][0], t[1][0]) for t in o['tr']])
    if len(P) < 30: return None
    d = np.hypot(P[:, 0] - gi['p'][0], P[:, 1] - gi['p'][1]); k = int(np.argmin(d))
    gi['dir'] = float(np.degrees(np.arctan2(P[k, 1] - gi['p'][1], P[k, 0] - gi['p'][0])) + rng.uniform(-25, 25))
    idx = [i for i in range(k + 20, len(P) - 10) if 60 < P[i, 0] < 1000 and 90 < P[i, 1] < 560 and np.hypot(*(P[i] - gi['p'])) > 230]
    if not idx: return None
    i = int(rng.choice(idx)); t = P[min(i + 1, len(P) - 1)] - P[i - 1]; t = t/(np.hypot(*t) + 1e-9); nrm = np.array([-t[1], t[0]])*rng.choice([-1, 1])
    cls = int(rng.integers(0, 2)); b = PLANET[cls][0]
    bp = P[i] + nrm*b*rng.uniform(0.2, 1.3)
    q = P[max(0, i - 25)] - bp  # 빔 = 들어오는 우주선 쪽(± 50°): 끄면 충돌, 켜면 밀려 비껴감
    bdir = float(np.degrees(np.arctan2(q[1], q[0])) + rng.uniform(-50, 50))
    lay['planets'].append(dict(p=(round(bp[0]), round(bp[1])), cls=cls, ab='blue', dir=bdir))
    return lay


def rand_lay2(rng):
    """GEN=2: 우주선 → 출발 직선 옆 블루(끄면 끌려 충돌, 빔이 직선 쪽에서 뒤로 0~75°) → 블루에 밀린 기준 경로를 자이언트 빔이 가로지름."""
    from sim19 import run
    from sim9 import PLANET
    sy = rng.uniform(170, 470); v = float(rng.choice([140, 180, 220, 260])); fuel = float(rng.choice([0.8, 1.0, 1.2]))
    cls = int(rng.integers(0, 2)); b = PLANET[cls][0]
    side = rng.choice([-1, 1]); off = rng.uniform(1.1, 2.0)*b  # 46처럼 출발 직선 옆(끄면 끌려 충돌), 빔 = 직선 쪽 ± 45°(뒤쪽으로)
    bl = dict(p=(round(rng.uniform(260, 460)), round(sy - side*off)), cls=cls, ab='blue', dir=float(90*side + side*rng.uniform(0, 75)))
    lay = dict(ship=(100, round(sy)), v0=(v, 0), fuel=fuel, planets=[bl])
    NF = int(round(fuel*60)); n = int(rng.integers(NF//4, NF))
    o = run(lay, [0], [n], L=0, maxf=900, trace=True)
    if o['res'][0] == 2: return None
    P = np.array([(t[0][0], t[1][0]) for t in o['tr']])
    idx = [i for i in range(len(P)) if np.hypot(*(P[i] - bl['p'])) > 220 and 120 < P[i, 0] < 1000 and 90 < P[i, 1] < 560]
    if len(idx) < 20: return None
    i = int(rng.choice(idx[:max(1, len(idx)*2//3)])); t = P[min(i + 1, len(P) - 1)] - P[i - 1]; t = t/(np.hypot(*t) + 1e-9)
    nrm = np.array([-t[1], t[0]])*rng.choice([-1, 1]); gc = int(rng.integers(0, 3)); gb, gr = PLANET[gc][0], PLANET[gc][1]
    gp = P[i] + nrm*rng.uniform(gb + 30, gr*0.8)
    gd = float(np.degrees(np.arctan2(-nrm[1], -nrm[0])) + rng.uniform(-25, 25))
    gi = dict(p=(round(gp[0]), round(gp[1])), cls=gc, ab='giant', dir=gd, phase=0.0)
    return dict(lay, planets=[gi, bl])


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay2(rng) if os.environ.get('GEN') == '2' else rand_lay(rng)
        if lay is None: continue
        best, hold, Ls, Ns = cells(lay)
        top = [c for c in np.argsort(-best)[:12] if best[c] >= int(os.environ.get('MINB', 60))]
        if not top: continue
        sc = {} if os.environ.get('NOSC') else shortcut(lay, top, best, hold, Ls, Ns)
        keep = top if os.environ.get('NOSC') else [c for c in top if int(c) in sc]
        if keep:
            print(int(best[keep[0]]), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c]), round(float(hold[c]), 2), sc.get(int(c))) for c in keep[:4]],
                  json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
