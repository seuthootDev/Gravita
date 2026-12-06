# T39 대안 (가) 측정: "창 안의 각 출발 L에서 달 하나를 지우면 실패"(같은 L 기준 필수성)로 완화하면 출발 창이 얼마나 되나.
import sys, json, numpy as np
import t39s2 as S
from sim9m import GX, GY
for line in open(sys.argv[1]):
    p = line.split(' ', 2); rest = p[2]
    if '{' not in rest: continue
    lay = json.loads(rest[rest.index('{'):]); Ls = np.arange(0, S.LMAX, S.LS); lens, Ha, ff = S.grid(lay, Ls, S.NS)
    R = Ha[:, :-1]; run_ok = np.zeros(R.shape[:1]+R.shape[2:], bool); c = np.zeros_like(run_ok, int)
    for j in range(R.shape[1]): c = np.where(R[:, j], c+1, 0); run_ok |= c >= 10
    G = run_ok | Ha[:, -1]; la = np.array(lens[:-1]); B = R[:, (la >= .7*ff) & (la <= .95*ff)].any(1); anyW = Ha.any(1)
    for k in range(2):
        mo = [i != k for i in range(2)]; _, Hk, _ = S.grid(lay, Ls, S.NS, moon_on=mo); G &= ~Hk.any(1)
    best = None
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            if not S.cell_ok(lay, gx, gy): continue
            v = G[:, a, b].copy(); v[Ls < S.START] = False; w, bs = S.runs(v, 0)
            if w == 0: continue
            s = Ls[bs[0]]; pre = (Ls >= s-S.START) & (Ls <= s-S.START+30)
            rec = (w*S.LS, int(s), [int(gx), int(gy)], bool(B[bs[0]:bs[1]+1, a, b].any()), not bool(anyW[pre, a, b].any()))
            if rec[3] and rec[4] and (best is None or rec[0] > best[0]): best = rec
    print(p[0], p[1], 'relaxed', best, json.dumps(lay), flush=True)
