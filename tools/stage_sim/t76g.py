# T76 Stage 42(원형 바람 입문, 금성 행성 하나, 정지 배치, L 0) Goal 칸 지도. t75g 틀에 rand_lay만 금성 배치.
#  구조: 우주선 → 옆바람 띠(방향을 꺾음) → 행성(속력에 따라 휨) → Goal.
#  배치(Goal 없음)의 (A × N) 궤적을 한 번에 돌려 24px 칸마다 "죽기 전에 지나는 (A,N)"을 모은다.
#  칸 점수 = A 창(좋은 A 연속, 좋은 A = WIN N 연속 ≥ 9프레임 또는 꾹, 그 A의 WIN N 비율 ≤ FRAC).
#  제외 칸: 무추진·바람 끔(모든 A,N)·이른 추진(A < AMIN0)이 지나는 칸.
#  사용: python t75g.py <seed> <수>  |  import해서 cells(lay)
import os, sys, json, time, numpy as np
MODE = os.environ.get('MODE', 'fly'); OFS = float(os.environ.get('OFS', 150))
from sim17 import run

FRAC = 0.7; C = 24; NX, NY = 48, 27; AST = 6; NST = 3; AMAX = 300; AMIN0 = int(os.environ.get("AMIN0", 12))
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
    Moff = visits(lay, As, Ns, wind_on=False); offc = Moff.sum((0, 1)); onc = M.sum((0, 1))
    e = M[:, 0, :].any(0).reshape(NY, NX).copy(); d = e.copy()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d |= np.roll(np.roll(e, dy, 0), dx, 1)
    # T76: 이른 추진 칸은 팽창 없이, 바람 끔은 "끔 WIN 수 > 켬의 OFFR배"면 제외
    excl = d.ravel() | (M[As < AMIN0].sum((0, 1)) > float(os.environ.get('EARLYR', 0))*np.maximum(onc, 1)) | (offc > float(os.environ.get('OFFR', 0.3))*np.maximum(onc, 1))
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
        if os.environ.get('UTURN') and (c % NX)*C + 12 > lay['planets'][0]['p'][0] - 60: best[c] = 0
    return best, M, As, Ns


PL = {0: (40, 200, 2.7e6), 1: (50, 240, 6.75e6), 2: (62, 280, 13.5e6)}  # 몸체, 영향권, 세기 (sim PLANET)


def rand_fly(rng):
    """왼쪽에서 오른쪽으로 지나가는 우주선 + 길목의 금성(바람 고리가 휘고 가감속)."""
    sy = rng.uniform(200, 440); v = float(rng.choice([100, 140, 170, 200, 240]))
    cls = int(rng.integers(0, 3)); spin = int(rng.choice([-1, 1]))
    return dict(ship=(100, round(sy)), v0=(v, 0), fuel=float(rng.choice([1.0, 1.2, 1.5])), wind=[],
                planets=[dict(p=(round(rng.uniform(380, 760)), round(sy + rng.uniform(-OFS, OFS))), cls=cls, ab='wind', spin=spin)])


def rand_lay(rng):
    """우주선이 금성 바람 고리 안(또는 바로 밖)에서 출발: 바람 방향(spin)이나 거슬러 접선으로. 바람이 돌려 키우다 놓는다."""
    cls = int(rng.integers(0, 3)); spin = int(rng.choice([-1, 1])); b, r, gs = PL[cls]
    px, py = rng.uniform(380, 780), rng.uniform(200, 420)
    d = rng.uniform(b + 34, r*0.7 + 20); th = rng.uniform(0, 2*np.pi)
    sx, sy = px + d*np.cos(th), py + d*np.sin(th)
    t = np.array([-np.sin(th), np.cos(th)])*spin*float(rng.choice([1, 1, -1]))
    v = float(np.sqrt(gs/d))*rng.uniform(0.75, 1.15)
    lay = dict(ship=(round(sx), round(sy)), v0=(round(t[0]*v, 1), round(t[1]*v, 1)), fuel=float(rng.choice([0.8, 1.0, 1.2, 1.5])), wind=[],
               planets=[dict(p=(round(px), round(py)), cls=cls, ab='wind', spin=spin)])
    return lay


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = (rand_fly if MODE == 'fly' else rand_lay)(rng); best, M, As, Ns = cells(lay)
        top = np.argsort(-best)[:4]
        if best[top[0]] >= int(os.environ.get("MINB", 60)):
            print(int(best[top[0]]), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c])) for c in top], json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
