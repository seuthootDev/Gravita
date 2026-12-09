# T76b Stage 42(전파 돌풍 입문, FRB 행성 하나, 정지 배치) Goal 칸 지도.
#  출발 L(0~179, 돌풍 주기 = 180이라 L은 위상과 같다) × 추진 길이 N(출발과 동시). L은 phase = L/60으로 바꿔 L 0에서 돌린다.
#  칸 점수 = L 창(좋은 L 원형 연속, 좋은 L = WIN N 연속 ≥ 30프레임 또는 꾹, 그 L의 WIN N 비율 ≤ FRAC).
#  제외 칸: 무추진(모든 L)·돌풍 끔(모든 N)이 지나는 칸(무추진은 2칸 팽창), 창이 LMAX보다 넓은 칸(출발 때가 안 중요).
#  GOFF=1: 중력 끔(L 3칸마다)이 지나는 칸도 제외(행성 중력도 필수).
#  Goal 칸은 행성 중심에서 GMIN(기본 200) 이상(파면에 밀려 떠나 닿는 곳).
#  사용: python t76bg.py <seed> <수>
import os, sys, json, time, numpy as np
from sim18 import run

FRAC = float(os.environ.get('FRAC', 0.85)); C = 24; NX, NY = 48, 27; LST = 4; NST = 3; LMAX = int(os.environ.get('LMAX', 130))
OFS = float(os.environ.get('OFS', 120)); GMIN = float(os.environ.get('GMIN', 200))
BAD = lambda cx, cy: (cy*C+12 < 60) or (cy*C+12 > 470) or (cx*C+12 > 1090) or (cx*C+12 < 60) or (cx*C+12 < 380 and cy*C+12 < 130) or (cx*C+12 > 560 and cy*C+12 > 470)


def visits(lay, Ls, Ns, maxf=1300, **kw):
    P = lay['planets'][0]; out = []
    for L in Ls:
        l2 = dict(lay, G=None, star=None, planets=[dict(P, phase=L/60.0)])
        o = run(l2, np.zeros(len(Ns), int), Ns, L=0, maxf=maxf, trace=True, **kw)
        V = np.zeros((len(Ns), NX*NY), bool); dead = o['fr']
        for k, (x, y, *_) in enumerate(o['tr']):
            alive = (dead == 0) | (k < dead - 1)
            ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C)
            idx = np.where(ins)[0]
            V[idx, (y[idx] // C).astype(int)*NX + (x[idx] // C).astype(int)] = True
        out.append(V)
    return np.array(out)


def cells(lay):
    NF = int(round(lay['fuel']*60)); Ls = np.arange(0, 180, LST); Ns = np.arange(0, NF + 1, NST)
    M = visits(lay, Ls, Ns)
    off = visits(lay, [0], Ns, wind_on=False)[0].any(0).reshape(NY, NX)
    e = M[:, 0, :].any(0).reshape(NY, NX); d = e.copy()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d |= np.roll(np.roll(e, dy, 0), dx, 1)
    if os.environ.get('GOFF'):
        off |= visits(lay, Ls[::3], Ns, grav=False).any((0, 1)).reshape(NY, NX)
    excl = (d | off).ravel()
    good = np.zeros((len(Ls), M.shape[2]), bool)
    for i in range(len(Ls)):
        r = np.zeros(M.shape[2], int); m = np.zeros(M.shape[2], int)
        for j in range(len(Ns)):
            r = np.where(M[i, j], r + 1, 0); m = np.maximum(m, r)
        good[i] = ((m*NST >= 30) | M[i, -1]) & (M[i].mean(0) <= FRAC)
    g2 = np.concatenate([good, good]); best = np.zeros(M.shape[2], int); r = np.zeros(M.shape[2], int)
    for i in range(len(g2)):
        r = np.where(g2[i], r + 1, 0); best = np.maximum(best, r)
    best = np.minimum(best, len(Ls))*LST
    for c in range(NX*NY):
        px, py = lay['planets'][0]['p']
        if excl[c] or BAD(c % NX, c // NX) or best[c] > LMAX or np.hypot((c % NX)*C+12-px, (c//NX)*C+12-py) < GMIN: best[c] = 0
    return best


def rand_lay(rng):
    sy = rng.uniform(160, 480); v = float(rng.choice([120, 160, 200, 240]))
    cls = int(rng.integers(0, 3))
    return dict(ship=(100, round(sy)), v0=(v, 0), fuel=float(rng.choice([0.8, 1.0, 1.2])),
                planets=[dict(p=(round(rng.uniform(420, 760)), round(sy + rng.uniform(-OFS, OFS))), cls=cls, ab='frb', phase=0.0)])


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay(rng); best = cells(lay)
        top = np.argsort(-best)[:4]
        if best[top[0]] >= int(os.environ.get("MINB", 60)):
            print(int(best[top[0]]), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c])) for c in top], json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
