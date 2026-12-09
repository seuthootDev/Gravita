# T81 Stage 46(블루 제트 입문, 정지 배치, L 0) Goal 칸 지도 = t75g 틀.
#  구조: 우주선 → 블루 제트 행성(돌아 나오는 길이 빔을 따라가면 튕겨 나감) → Goal.
#  배치(Goal 없음)의 (A × N) 궤적을 한 번에 돌려 24px 칸마다 "죽기 전에 지나는 (A,N)"을 모은다.
#  칸 점수 = A 창(좋은 A 연속, 좋은 A = WIN N 연속 ≥ 9프레임 또는 꾹, 그 A의 WIN N 비율 ≤ FRAC).
#  제외 칸: 무추진·제트 끔(모든 A,N)·이른 추진(A < AMIN0)이 지나는 칸.
#  사용: python t75g.py <seed> <수>  |  import해서 cells(lay)
import os, sys, json, time, numpy as np
from sim19 import run
import sim19
if os.environ.get('BACC'): sim19.BLUE_ACCEL = float(os.environ['BACC'])
if os.environ.get('BREACH'): sim19.BLUE_REACH = float(os.environ['BREACH'])

FRAC = 0.7; C = 24; NX, NY = 48, 27; AST = 6; NST = 3; AMAX = int(os.environ.get('AMAX', 300)); AMIN0 = int(os.environ.get('AMIN0', 12))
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
    off = visits(lay, As, Ns, jet_on=False).any((0, 1))
    def dil(m, k):
        e = m.reshape(NY, NX); d = e.copy()
        for dy in range(-k, k + 1):
            for dx in range(-k, k + 1):
                d |= np.roll(np.roll(e, dy, 0), dx, 1)
        return d
    d = dil(M[:, 0, :].any(0), 2) | dil(M[As < AMIN0].any((0, 1)), int(os.environ.get('DEARLY', 2))) | dil(off, int(os.environ.get('DOFF', 1)))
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


PX0 = float(os.environ.get('PX0', 380)); PV = [float(t) for t in os.environ.get('PV', '140,180,220,260').split(',')]


def rand_lay(rng):
    sy = rng.uniform(160, 480); v = float(rng.choice(PV))
    if os.environ.get('TWO'):
        bx = rng.uniform(PX0, 640); ox = rng.uniform(bx + 220, 980)
        if rng.random() < 0.5: bx, ox = ox - 0, bx  # 순서 바꿈(보통 → 블루)
        return dict(ship=(100, round(sy)), v0=(v, 0), fuel=float(rng.choice([0.8, 1.0, 1.2])),
                    planets=[dict(p=(round(bx), round(rng.uniform(110, 540))), cls=int(rng.integers(0, 2)), ab='blue', dir=float(rng.integers(0, 24))*15.0),
                             dict(p=(round(ox), round(rng.uniform(110, 540))), cls=int(rng.integers(0, 3)))])
    px = rng.uniform(PX0, float(os.environ.get('PX1', 760))); py = sy + rng.uniform(-150, 150)
    return dict(ship=(100, round(sy)), v0=(v, 0), fuel=float(rng.choice([0.8, 1.0, 1.2])),
                planets=[dict(p=(round(px), round(py)), cls=int(rng.integers(0, 3)), ab='blue', dir=float(rng.integers(0, 24))*15.0)])


def align(lay, G):
    """G에 닿는 계획(A 6, N 3)이 블루 빔 안에 있는 프레임의 평균 cos(속도, 빔 방향). 1 = 빔을 따라감, -1 = 거슬러."""
    from sim9 import PLANET
    As, Ns = grid(lay['fuel']); AA, NN = np.meshgrid(As, Ns, indexing='ij'); A = AA.ravel()
    o = run(dict(lay, G=G), A, A + NN.ravel(), L=0, maxf=1300, trace=True)
    w = np.nonzero(o['res'] == 1)[0]
    if not len(w): return -2
    P = lay['planets'][0]; d = np.radians(P['dir']); dx, dy = np.cos(d), np.sin(d); b, r, *_ = PLANET[P['cls']]
    tot = []; 
    for (x, y, vx, vy, _) in o['tr']:
        rx = x[w] - P['p'][0]; ry = y[w] - P['p'][1]; al = rx*dx + ry*dy; sd = rx*dy - ry*dx
        ins = (al >= b) & (al < r*0.6) & (np.abs(sd) < 20)
        if ins.any():
            v = np.hypot(vx[w], vy[w]) + 1e-9; tot += list(((vx[w]*dx + vy[w]*dy)/v)[ins])
    return float(np.mean(tot)) if tot else -2


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay(rng); best, M, As, Ns = cells(lay)
        top = np.argsort(-best)[:4]
        if best[top[0]] >= int(os.environ.get('MINB', 60)):
            al = align(lay, (int(top[0] % NX*C+12), int(top[0]//NX*C+12)))
            if al < float(os.environ.get('ALMIN', -2)): continue
            print(int(best[top[0]]), round(al, 2), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c])) for c in top], json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
