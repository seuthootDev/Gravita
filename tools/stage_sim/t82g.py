# T82 Stage 47(자이언트 제트 입문, 정지 배치) Goal 칸 지도 = t76bg 틀.
#  출발 L(0~239, 빔 주기 240이라 L은 위상과 같다) × 추진 길이 N(출발과 동시). L은 phase = L/60으로 바꿔 L 0에서 돌린다.
#  칸 점수 = L 창(좋은 L 원형 연속, 좋은 L = WIN N 연속 ≥ 30프레임 또는 꾹, 그 L의 WIN N 비율 ≤ FRAC).
#  제외 칸: 무추진(모든 L)이 지나는 칸(2칸 팽창), 창이 LMAX보다 넓은 칸(출발 때가 안 중요), 행성에서 GMIN 안.
#  GOFF=1: 중력 끔(L 3칸마다)이 지나는 칸도 제외(행성 중력도 필수). TWO=1: 보통 행성 하나 더.
#  사용: python t82g.py <seed> <수>
import os, sys, json, time, numpy as np
from sim19 import run

FRAC = float(os.environ.get('FRAC', 0.85)); C = 24; NX, NY = 48, 27; LST = 4; NST = 3; LMAX = int(os.environ.get('LMAX', 170)); PER = 240
OFS = float(os.environ.get('OFS', 120)); GMIN = float(os.environ.get('GMIN', 150))
BAD = lambda cx, cy: (cy*C+12 < 60) or (cy*C+12 > 470) or (cx*C+12 > 1090) or (cx*C+12 < 60) or (cx*C+12 < 380 and cy*C+12 < 130) or (cx*C+12 > 560 and cy*C+12 > 470)


def with_phase(lay, L):
    return dict(lay, planets=[dict(lay['planets'][0], phase=lay['planets'][0].get('phase', 0.0) + L/60.0)] + lay['planets'][1:])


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


def cells(lay):
    NF = int(round(lay['fuel']*60)); Ls = np.arange(0, PER, LST); Ns = np.arange(0, NF + 1, NST)
    M = visits(lay, Ls, Ns)
    e = M[:, 0, :].any(0).reshape(NY, NX); d = e.copy()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d |= np.roll(np.roll(e, dy, 0), dx, 1)
    if os.environ.get('GOFF'):
        d |= visits(lay, Ls[::6], Ns, grav=False).any((0, 1)).reshape(NY, NX)
    excl = d.ravel()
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
    px, py = lay['planets'][0]['p']
    for c in range(NX*NY):
        if excl[c] or BAD(c % NX, c // NX) or best[c] > LMAX or np.hypot((c % NX)*C+12-px, (c//NX)*C+12-py) < GMIN: best[c] = 0
    return best


def rand_lay(rng):
    sy = rng.uniform(160, 480); v = float(rng.choice([140, 180, 220, 260]))
    pl = [dict(p=(round(rng.uniform(400, 760)), round(sy + rng.uniform(-OFS, OFS))), cls=int(rng.integers(0, 3)), ab='giant',
               dir=float(rng.integers(0, 24))*15.0, phase=0.0)]
    if os.environ.get('TWO'):
        pl.append(dict(p=(round(rng.uniform(380, 1000)), round(rng.uniform(110, 540))), cls=int(rng.integers(0, 3))))
    return dict(ship=(100, round(sy)), v0=(v, 0), fuel=float(rng.choice([0.8, 1.0, 1.2])), planets=pl)


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay(rng); best = cells(lay)
        top = np.argsort(-best)[:4]
        if best[top[0]] >= int(os.environ.get("MINB", 60)):
            print(int(best[top[0]]), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c])) for c in top], json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
