# T67 Stage 37 배치 탐색(지자기 폭풍 입문). 우주선 → 오른쪽 직진 → 지자기 폭풍(초록 = 시계 = 아래로 휨) → Goal.
#  직진(폭풍 끔)이면 행성 충돌, 보라면 위로 휘어 실패. 판단 ① 출발 L(초록일 때 들어감) ② 추진 길이 N(빠를수록 덜 휨).
#  사용: python t67s.py <seed> <수>  → 점수 좋은 배치 출력(JSON 한 줄씩).
import sys, json, time, numpy as np
from sim16 import run

FUEL = 1.2; NF = int(round(FUEL*60))
NS = np.arange(0, NF + 1, 2)


def table(lay, Ls, Ns=NS, maxf=1500, **kw):
    T = {}
    for L in Ls:
        o = run(lay, np.full(len(Ns), L), L + Ns, L=L, maxf=maxf, **kw)
        T[L] = (o['res'] == 1)
    return T


def good_window(T, Ns, need=30):
    step = Ns[1] - Ns[0]; best = cur = 0; s0 = None; bs = None; prev = None
    for L in sorted(T):
        w = T[L]; run_ = 0; mx = 0
        for v in w:
            run_ = run_ + 1 if v else 0; mx = max(mx, run_)
        good = mx*step >= need or w[-1]
        if good and prev is not None and L - prev <= (sorted(T)[1]-sorted(T)[0]) and cur:
            cur += L - prev
        elif good: cur = 1; s0 = L
        else: cur = 0
        if cur > best: best = cur; bs = (s0, L)
        prev = L
    return best, bs


def score(lay, Lstep=4):
    Ls = list(range(0, 2*int(lay['geo'][0]['flip']*60) + 1, Lstep))
    T = table(lay, Ls)
    if any(T[L].any() for L in Ls if L < 32): return -1, None
    tot = sum(int(T[L].sum()) for L in Ls)
    if tot == 0: return 0, None
    w, bs = good_window(T, NS)
    # 끔 검사(행 하나): 가장 좋은 L에서 폭풍 끔 WIN 0
    if bs:
        Lm = (bs[0] + bs[1]) // 2 // Lstep * Lstep
        off = run(lay, np.full(len(NS), Lm), Lm + NS, L=Lm, maxf=1500, geo_on=False)
        if (off['res'] == 1).any(): return -2, None
    nothr = sum(int(T[L][0]) for L in Ls)
    if nothr: return -3, None
    return w*Lstep, dict(bs=bs, tot=tot)


def rand_lay(rng):
    sy = rng.uniform(150, 300)
    gx = rng.uniform(360, 520); gr = rng.uniform(80, 120)
    px = rng.uniform(gx + 220, 900); cls = int(rng.integers(0, 3))
    G = (rng.uniform(gx + 120, 1000), rng.uniform(sy + 80, 470))
    flip = float(rng.choice([2.5, 3.0]))
    return dict(ship=(100, round(sy)), v0=(200, 0), fuel=FUEL, G=(round(G[0]), round(G[1])),
                planets=[dict(p=(round(px), round(sy + rng.uniform(-30, 30))), cls=cls)],
                geo=[dict(p=(round(gx), round(sy + rng.uniform(-20, 20))), r=round(gr), flip=flip, phase=float(rng.choice([0.0, flip])))])


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    for i in range(cnt):
        lay = rand_lay(rng); s, info = score(lay)
        if s >= 60: print(s, json.dumps(info), json.dumps(lay), flush=True)
    print('done', time.time() - t0, file=sys.stderr)
