# T39 3차 탐색(사람 결정 (가)): t39s2 무작위 배치 + 같은 L 기준 필수성 + Goal이 아이템 바·출발 패널(x>660,y>450)에 안 가림.
# python t39s3.py <seed> <count> [out.jsonl]
import sys, json, numpy as np
import t39s2 as S
from sim9m import GX, GY


def score(lay):
    Ls = np.arange(0, S.LMAX, S.LS); lens, Ha, ff = S.grid(lay, Ls, S.NS)
    R = Ha[:, :-1]; run_ok = np.zeros(R.shape[:1]+R.shape[2:], bool); c = np.zeros_like(run_ok, int)
    for j in range(R.shape[1]): c = np.where(R[:, j], c+1, 0); run_ok |= c >= 10
    G = run_ok | Ha[:, -1]; la = np.array(lens[:-1]); B = R[:, (la >= .7*ff) & (la <= .95*ff)].any(1); anyW = Ha.any(1)
    vis = np.zeros((len(GX), len(GY)), bool)
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            vis[a, b] = not (gx > 660 and gy > 450) and S.cell_ok(lay, gx, gy)
    if not (G.any(0) & vis).any(): return None
    for k in range(2):
        mo = [i != k for i in range(2)]; _, Hk, _ = S.grid(lay, Ls, S.NS, moon_on=mo); G &= ~Hk.any(1)
    best = None
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            if not vis[a, b]: continue
            v = G[:, a, b].copy(); v[Ls < S.START] = False; w, bs = S.runs(v, 0)
            if w*S.LS < 96: continue
            s = Ls[bs[0]]; pre = (Ls >= s-S.START) & (Ls <= s-S.START+30)
            if not B[bs[0]:bs[1]+1, a, b].any() or anyW[pre, a, b].any(): continue
            rec = (w*S.LS, int(s), [int(gx), int(gy)])
            if best is None or rec[0] > best[0]: best = rec
    return best

if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); fn = sys.argv[3] if len(sys.argv) > 3 else None
    rng = np.random.default_rng(seed)
    for k in range(cnt):
        lay = S.perturb(rng); s = score(lay)
        if s:
            print(seed, k, s, json.dumps(lay), flush=True)
            if fn:
                with open(fn, 'a') as fh: fh.write(json.dumps(dict(lay=lay, top=s)) + '\n')
