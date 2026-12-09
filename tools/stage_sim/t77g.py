# T77 Stage 43(맞바람 제동, 정지 배치, L 0) Goal 칸 지도 — t75g 틀 + 지름길(띠 능력 무효)을 첫 단계 조건에.
#  구조: 빠른 우주선 → 맞바람 띠(속력을 깎음) → 행성(느려진 배를 휨) → Goal.
#  칸 점수 = 기본 A 창(t75g와 같은 "좋은 A"). 제외 칸 = 방치·중력 끔(모든 A,N)·이른 추진(A < AMIN0)이 지나는 칸 + 2칸 팽창.
#  바람 끔 칸은 제외하지 않는다(지름길이 쓰는 길). 칸마다 무효 A 창(바람 끔, A < 12 제외 없음)도 잰다.
#  출력 = 기본 A 창 ≥ 60 이고 무효 A 창 ≥ 2 × 기본(또는 무효에서 방치·이른 추진 WIN = 판단 ① 사라짐)인 칸 상위.
#  셋째 인자(아무거나)를 주면 지름길 조건 없이 기본 A 창 ≥ 60 칸 모두 출력(진단용).
#  사용: python t77g.py <seed> <수>
import sys, json, time, numpy as np
from t75g import grid, visits, C, NX, NY, AST, NST, BAD, FRAC, AMIN0


def good_run(M, As):
    good = np.zeros((len(As), M.shape[2]), bool)
    for i in range(len(As)):
        r = np.zeros(M.shape[2], int); m = np.zeros(M.shape[2], int)
        for j in range(M.shape[1]):
            r = np.where(M[i, j], r + 1, 0); m = np.maximum(m, r)
        good[i] = ((m*NST >= 9) | M[i, -1]) & (M[i].mean(0) <= FRAC)
    best = np.zeros(M.shape[2], int); r = np.zeros(M.shape[2], int)
    for i in range(len(As)):
        r = np.where(good[i], r + 1, 0); best = np.maximum(best, r)
    return best*AST


def dil(e):
    e = e.reshape(NY, NX); d = e.copy()
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d |= np.roll(np.roll(e, dy, 0), dx, 1)
    return d.ravel()


def cells(lay):
    As, Ns = grid(lay['fuel'])
    M = visits(lay, As, Ns)
    MI = visits(lay, As, Ns, wind_on=False)
    off = visits(lay, As, Ns, grav=False).any((0, 1))
    excl = dil(off | M[:, 0, :].any(0) | M[As < AMIN0].any((0, 1)))
    best = good_run(M, As); ib = good_run(MI, As); idrift = MI[:, 0, :].any(0) | MI[As < AMIN0].any((0, 1))
    for c in range(NX*NY):
        if excl[c] or BAD(c % NX, c // NX): best[c] = 0
    return best, ib, idrift


def rand_lay(rng):
    sy = rng.uniform(180, 460); v = float(rng.choice([200, 240, 280, 320]))
    ang = 180 + rng.uniform(-70, 70)
    bx = rng.uniform(300, 560); by = sy + rng.uniform(-50, 50)
    lay = dict(ship=(100, round(sy)), v0=(v, 0), fuel=float(rng.choice([0.8, 1.0, 1.2])),
               wind=[dict(p=(round(bx), round(by)), size=(round(rng.uniform(160, 300)), round(rng.uniform(120, 220))), ang=round(ang))],
               planets=[dict(p=(round(rng.uniform(bx + 120, 900)), round(rng.uniform(110, 540))), cls=int(rng.integers(0, 3)))])
    return lay


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay(rng); best, ib, idrift = cells(lay)
        ok = (best >= 60) & ((ib >= 2*best) | idrift) if len(sys.argv) < 4 else (best >= 60)
        if ok.any():
            top = np.argsort(-(best*ok))[:4]
            print(int(best[top[0]]), [(int(c % NX*C+12), int(c//NX*C+12), int(best[c]), int(ib[c]), bool(idrift[c])) for c in top if ok[c]],
                  json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
