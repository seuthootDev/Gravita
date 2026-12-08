# T67 Goal 칸 지도: 배치(Goal 없음)의 (L × N) 궤적을 한 번씩 돌려 24px 칸마다 "죽기 전에 지나는 (L,N)"을 모은다.
#  칸 점수 = 출발 창(좋은 L 연속, 좋은 L = WIN 길이 연속 ≥ 30프레임 또는 끝까지 꾹). 시작 0.5초 안 WIN·무추진·폭풍 끔은 그 칸 제외.
#  사용: python t67g.py <seed> <수>  (무작위 배치)  |  import해서 cells(lay)
import sys, json, time, numpy as np
from sim16 import run

FRAC = 0.7; FUEL = 1.2; NF = int(round(FUEL*60)); NS = np.arange(0, NF + 1, 2); C = 24; NX, NY = 48, 27
BAD = lambda cx, cy: (cy*C+12 < 60) or (cy*C+12 > 470) or (cx*C+12 > 1090) or (cx*C+12 > 560 and cy*C+12 > 470) or (cx*C+12 < 380 and cy*C+12 < 110) or (cy*C+12 > 575 and cx*C+12 < 560)


def visits(lay, L, Ns, maxf=1300, **kw):
    o = run(dict(lay, G=None), np.full(len(Ns), L), L + Ns, L=L, maxf=maxf, trace=True, **kw)
    V = np.zeros((len(Ns), NX*NY), bool)
    dead = o['fr']
    for k, (x, y, *_ ) in enumerate(o['tr']):
        f = L + k
        alive = (dead == 0) | (f < dead - 1)
        cx = np.clip((x // C).astype(int), 0, NX-1); cy = np.clip((y // C).astype(int), 0, NY-1)
        ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C)
        idx = np.where(ins)[0]; V[idx, cy[idx]*NX + cx[idx]] = True
    return V


def cells(lay, Lstep=4, Lmax=None):
    h2 = 2*int(round(lay['geo'][0]['flip']*60)); Ls = list(range(0, (Lmax or h2), Lstep))
    M = np.stack([visits(lay, L, NS) for L in Ls])  # (L, N, cell)
    off = visits(lay, 60, NS, geo_on=False).any(0)
    excl = off | M[:, 0, :].any(0) | M[[i for i, L in enumerate(Ls) if L < 32]].any((0, 1))
    # 좋은 L
    run_ = np.zeros(M.shape[2], int); mx = np.zeros_like(run_)
    for j in range(len(NS)):
        run_ = np.where(M[:, j, :], run_ + 1, 0) if False else run_
    goodL = np.zeros((len(Ls), M.shape[2]), bool)
    for i in range(len(Ls)):
        r = np.zeros(M.shape[2], int); m = np.zeros(M.shape[2], int)
        for j in range(len(NS)):
            r = np.where(M[i, j], r + 1, 0); m = np.maximum(m, r)
        goodL[i] = ((m*2 >= 30) | M[i, -1]) & (M[i].mean(0) <= FRAC)
    # 주기 둘레(끝과 처음 이어짐 무시) 가장 긴 연속
    best = np.zeros(M.shape[2], int); r = np.zeros(M.shape[2], int)
    for i in range(len(Ls)):
        r = np.where(goodL[i], r + 1, 0); best = np.maximum(best, r)
    best = best*Lstep
    for c in range(NX*NY):
        if excl[c] or BAD(c % NX, c // NX): best[c] = 0
    return best, M, Ls


def rand_lay(rng):
    sy = rng.uniform(150, 300); gx = rng.uniform(340, 520)
    flip = float(rng.choice([2.5, 3.0]))
    return dict(ship=(100, round(sy)), v0=(200, 0), fuel=FUEL,
                planets=[dict(p=(round(rng.uniform(gx + 200, 880)), round(sy + rng.uniform(-30, 30))), cls=int(rng.integers(0, 3)))],
                geo=[dict(p=(round(gx), round(sy + rng.uniform(-25, 25))), r=round(rng.uniform(80, 120)), flip=flip,
                          phase=float(rng.choice([0.0, flip])))])


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay(rng); best, M, Ls = cells(lay)
        top = np.argsort(-best)[:4]
        if best[top[0]] >= 60:
            print(int(best[top[0]]), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c])) for c in top], json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
