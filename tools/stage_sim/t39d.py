# T39 진단: t39s2 거름마다 몇 칸이 떨어지는지 센다. python t39d.py <seed> <count>
import sys, json, numpy as np
import t39s2 as S
from sim9m import GX, GY
seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed)
for k in range(cnt):
    lay = S.perturb(rng); Ls = np.arange(0, S.LMAX, S.LS); lens, Ha, ff = S.grid(lay, Ls, S.NS)
    need = 10; R = Ha[:, :-1]; run_ok = np.zeros(R.shape[:1]+R.shape[2:], bool); c = np.zeros_like(run_ok, int)
    for j in range(R.shape[1]): c = np.where(R[:, j], c+1, 0); run_ok |= c >= need
    G = run_ok | Ha[:, -1]; la = np.array(lens[:-1]); B = R[:, (la >= .7*ff) & (la <= .95*ff)].any(1); anyW = Ha.any(1)
    st = [0, 0, 0, 0]; best = None
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            if not S.cell_ok(lay, gx, gy): continue
            v = G[:, a, b].copy(); v[Ls < S.START] = False; w, bs = S.runs(v, 0)
            if w*S.LS < 96: continue
            st[0] += 1; s = Ls[bs[0]]
            if not B[bs[0]:bs[1]+1, a, b].any(): continue
            st[1] += 1
            pre = (Ls >= s-S.START) & (Ls <= s-S.START+30)
            if anyW[pre, a, b].any(): continue
            st[2] += 1
            if best is None or w > best[0]: best = (w*S.LS, int(s), [int(gx), int(gy)])
    print(seed, k, 'win96', st[0], '+band', st[1], '+pre', st[2], best, json.dumps(lay) if best else '', flush=True)
