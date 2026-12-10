# T92 Stage 51(마그네타 입문 꺾임 + 블루 제트) Goal 칸 지도 = t84g 틀(sim20).
#  planets[0] = 마그네타(L = phase + L/60, SGR 주기 300), planets[1] = 블루(정지).
#  생성: 출발 직선 옆 블루(끄면 끌려 충돌, 빔 = 직선 쪽에서 뒤로) → 블루에 밀린 기준 경로 옆에 마그네타(경로가 영역을 지남,
#   spin = 바깥으로 꺾이는 쪽).
#  칸 점수 = 좋은 L 원형 연속(좋은 L = WIN N 연속 ≥ 30프레임 또는 꾹, WIN N 비율 ≤ FRAC). 제외 칸 = 방치·블루 끔(BOFF)·
#   마그네타 능력 무효(창 > 기본/3)·창 > LMAX·행성 가까이.
#  사용: python t92g.py <seed> <수>   (env MINB 기본 60)
import os, sys, json, time, numpy as np
from sim20 import run
from sim9 import PLANET

C = 24; NX, NY = 48, 27; LST = 5; NST = 3; PER = 300
FRAC = float(os.environ.get('FRAC', 0.7)); LMAX = int(os.environ.get('LMAX', 230)); BOFF = float(os.environ.get('BOFF', 0.25))
BAD = lambda cx, cy: (cy*C+12 < 60) or (cy*C+12 > 470) or (cx*C+12 > 1090) or (cx*C+12 < 60) or (cx*C+12 < 380 and cy*C+12 < 130) or (cx*C+12 > 560 and cy*C+12 > 470)


def with_phase(lay, L):
    return dict(lay, planets=[dict(lay['planets'][0], phase=lay['planets'][0].get('phase', 0.0) + L/60.0)] + lay['planets'][1:])


def with_item(lay, k, it):
    pl = [dict(p) for p in lay['planets']]; pl[k]['item'] = it
    return dict(lay, planets=pl)


def visits(lay, Ls, Ns, maxf=1300, **kw):
    out = []
    for L in Ls:
        l2 = dict(with_phase(lay, L), G=None, star=None)
        o = run(l2, np.zeros(len(Ns), int), Ns, L=0, maxf=maxf, trace=True, **kw)
        V = np.zeros((len(Ns), NX*NY), bool); dead = o['fr']
        for k, (x, y, *_) in enumerate(o['tr']):
            alive = (dead == 0) | (k < dead - 1)
            ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C)
            idx = np.where(ins)[0]
            V[idx, (y[idx] // C).astype(int)*NX + (x[idx] // C).astype(int)] = True
        out.append(V)
    return np.array(out)


def dil(e, k):
    d = e.copy()
    for dy in range(-k, k + 1):
        for dx in range(-k, k + 1):
            d |= np.roll(np.roll(e, dy, 0), dx, 1)
    return d


def window(M):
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


def cells(lay):
    NF = int(round(lay['fuel']*60)); Ls = np.arange(0, PER, LST); Ns = np.arange(0, NF + 1, NST)
    M = visits(lay, Ls, Ns)
    excl = dil(M[:, 0, :].any(0).reshape(NY, NX), 2).ravel()
    best, hold = window(M)
    Mb = visits(with_item(lay, 1, 'ability_off'), Ls[::2], Ns); bb, _ = window(Mb)
    Mm = visits(with_item(lay, 0, 'ability_off'), Ls[::2], Ns); bm, _ = window(Mm)
    excl = excl | (Mb.sum((0, 1))*2 > BOFF*M.sum((0, 1))) | (bb*2 > best/3) | (bm*2 > best/3)
    for c in range(NX*NY):
        if excl[c] or BAD(c % NX, c // NX) or best[c] > LMAX: best[c] = 0
        for p in lay['planets']:
            if np.hypot((c % NX)*C+12-p['p'][0], (c//NX)*C+12-p['p'][1]) < 110: best[c] = 0
    return best, hold


def rand_lay(rng):
    sy = rng.uniform(170, 470); v = float(rng.choice([140, 180, 220, 260])); fuel = float(rng.choice([0.8, 1.0, 1.2]))
    cls = int(rng.integers(0, 2)); b = PLANET[cls][0]
    side = rng.choice([-1, 1]); off = rng.uniform(1.1, 2.0)*b
    bl = dict(p=(round(rng.uniform(260, 440)), round(sy - side*off)), cls=cls, ab='blue', dir=float(90*side + side*rng.uniform(0, 75)))
    lay = dict(ship=(100, round(sy)), v0=(v, 0), fuel=fuel, planets=[bl])
    NF = int(round(fuel*60)); n = int(rng.integers(NF//4, NF*3//4))
    o = run(lay, [0], [n], L=0, maxf=900, trace=True)
    if o['res'][0] == 2: return None
    P = np.array([(t[0][0], t[1][0]) for t in o['tr']])
    idx = [i for i in range(len(P)) if np.hypot(*(P[i] - bl['p'])) > 230 and 300 < P[i, 0] < 900 and 120 < P[i, 1] < 520]
    if len(idx) < 20: return None
    i = int(rng.choice(idx[:max(1, len(idx)//2)])); t = P[min(i + 1, len(P) - 1)] - P[i - 1]; t = t/(np.hypot(*t) + 1e-9)
    s = rng.choice([-1, 1]); nrm = np.array([-t[1], t[0]])*s
    mc = int(rng.choice([0, 0, 1])); mb = PLANET[mc][0]
    mp = P[i] + nrm*(mb + rng.uniform(20, 55))
    cross = t[0]*nrm[1] - t[1]*nrm[0]
    mg = dict(p=(round(mp[0]), round(mp[1])), cls=mc, ab='magnetar', spin=int(-np.sign(cross)), phase=round(float(rng.uniform(0, 5)), 2))
    if not (150 < mg['p'][1] < 380 and 380 < mg['p'][0] < 860): return None
    out = dict(lay, planets=[mg, bl])
    # 꺾임 확인(GEN 2): 링 끈 기준 경로의 마지막 방향이 마그네타 능력 무효와 BEND도 이상 달라야 한다
    a = run(dict(out, planets=[dict(mg, item='ability_off'), bl]), [0], [n], L=0, maxf=900, trace=True)
    b = run(out, [0], [n], L=0, maxf=900, trace=True, ability_on=True)
    if b['res'][0] == 2 or b['mgr_f'][0] < 8: return None
    def head(o):
        P = np.array([(t[0][0], t[1][0]) for t in o['tr']]); k = min(len(P) - 1, int(o['fr'][0] or len(P)) - 2); d = P[k] - P[max(0, k - 5)]
        return np.degrees(np.arctan2(d[1], d[0]))
    if abs((head(a) - head(b) + 180) % 360 - 180) < float(os.environ.get('BEND', 50)): return None
    return out


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay(rng)
        if lay is None: continue
        best, hold = cells(lay)
        top = [c for c in np.argsort(-best)[:12] if best[c] >= int(os.environ.get('MINB', 60))]
        if top:
            print(int(best[top[0]]), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c]), round(float(hold[c]), 2)) for c in top[:4]],
                  json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
