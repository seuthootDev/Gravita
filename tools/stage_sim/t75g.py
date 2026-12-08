# T75 Stage 41(직선 바람 입문, 정지 배치, L 0) Goal 칸 지도.
#  구조: 우주선 → 옆바람 띠(방향을 꺾음) → 행성(속력에 따라 휨) → Goal.
#  배치(Goal 없음)의 (A × N) 궤적을 한 번에 돌려 24px 칸마다 "죽기 전에 지나는 (A,N)"을 모은다.
#  칸 점수 = A 창(좋은 A 연속, 좋은 A = WIN N 연속 ≥ 9프레임 또는 꾹, 그 A의 WIN N 비율 ≤ FRAC).
#  제외 칸: 무추진·바람 끔(모든 A,N)·이른 추진(A < AMIN0)이 지나는 칸.
#  사용: python t75g.py <seed> <수>  |  import해서 cells(lay)
import sys, json, time, numpy as np
from sim17 import run

FRAC = 0.7; C = 24; NX, NY = 48, 27; AST = 6; NST = 3; AMAX = 300; AMIN0 = 12
BAD = lambda cx, cy: (cy*C+12 < 60) or (cy*C+12 > 470) or (cx*C+12 > 1090) or (cx*C+12 < 60) or (cx*C+12 < 380 and cy*C+12 < 130) or (cx*C+12 > 560 and cy*C+12 > 470)


def grid(fuel):
    NF = int(round(fuel*60)); As = np.arange(0, AMAX + 1, AST); Ns = np.arange(0, NF + 1, NST)
    return As, Ns


def visits(lay, As, Ns, maxf=1300, **kw):
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); A = AA.ravel(); B = (AA + NN).ravel()
    o = run(dict(lay, G=None, star=None), A, B, L=0, maxf=maxf, trace=True, **kw)
    V = np.zeros((len(A), NX*NY), bool); dead = o['fr']
    for k, (x, y, *_) in enumerate(o['tr']):
        alive = (dead == 0) | (k < dead - 1)
        ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C)
        idx = np.where(ins)[0]
        V[idx, (y[idx] // C).astype(int)*NX + (x[idx] // C).astype(int)] = True
    return V.reshape(len(As), len(Ns), -1)


def maxrun(v):
    r = m = 0
    for x in v: r = r + 1 if x else 0; m = max(m, r)
    return m


def cells(lay):
    As, Ns = grid(lay['fuel'])
    M = visits(lay, As, Ns)
    off = visits(lay, As, Ns, wind_on=False).any((0, 1))
    excl = off | M[:, 0, :].any(0) | M[As < AMIN0].any((0, 1))
    e = excl.reshape(NY, NX).copy(); d = e.copy()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d |= np.roll(np.roll(e, dy, 0), dx, 1)
    excl = d.ravel()
    good = np.zeros((len(As), M.shape[2]), bool)
    for i in range(len(As)):
        r = np.zeros(M.shape[2], int); m = np.zeros(M.shape[2], int)
        for j in range(len(Ns)):
            r = np.where(M[i, j], r + 1, 0); m = np.maximum(m, r)
        good[i] = ((m*NST >= 9) | M[i, -1]) & (M[i].mean(0) <= FRAC)
    best = np.zeros(M.shape[2], int); r = np.zeros(M.shape[2], int)
    for i in range(len(As)):
        r = np.where(good[i], r + 1, 0); best = np.maximum(best, r)
    best = best*AST
    for c in range(NX*NY):
        if excl[c] or BAD(c % NX, c // NX): best[c] = 0
    return best, M, As, Ns


def rand_lay(rng):
    sy = rng.uniform(200, 440); v = float(rng.choice([140, 160, 180, 200]))
    ang = float(rng.choice([-1, 1]))*rng.uniform(40, 140)
    bx = rng.uniform(320, 520); by = sy + rng.uniform(-40, 40)
    lay = dict(ship=(100, round(sy)), v0=(v, 0), fuel=float(rng.choice([0.8, 1.0, 1.2])),
               wind=[dict(p=(round(bx), round(by)), size=(round(rng.uniform(160, 300)), round(rng.uniform(120, 220))), ang=round(ang))],
               planets=[dict(p=(round(rng.uniform(bx + 180, 930)), round(rng.uniform(110, 540))), cls=int(rng.integers(0, 3)))])
    return lay


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay(rng); best, M, As, Ns = cells(lay)
        top = np.argsort(-best)[:4]
        if best[top[0]] >= 60:
            print(int(best[top[0]]), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c])) for c in top], json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
