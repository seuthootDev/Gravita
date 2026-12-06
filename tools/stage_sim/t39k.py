# T39 진단 2: t39d 출력 배치마다 (a) 달 끔 검사를 통과하는 칸 중 최대 출발 창, (b) 창 최대 칸의 달 끔 WIN L 수.
import sys, json, numpy as np
import t39s2 as S
from sim9m import GX, GY
for line in open(sys.argv[1]):
    p = line.split(' ', 2); rest = p[2]
    if '{' not in rest: continue
    lay = json.loads(rest[rest.index('{'):]); Ls = np.arange(0, S.LMAX, S.LS); lens, Ha, ff = S.grid(lay, Ls, S.NS)
    R = Ha[:, :-1]; run_ok = np.zeros(R.shape[:1]+R.shape[2:], bool); c = np.zeros_like(run_ok, int)
    for j in range(R.shape[1]): c = np.where(R[:, j], c+1, 0); run_ok |= c >= 10
    G = run_ok | Ha[:, -1]; la = np.array(lens[:-1]); B = R[:, (la >= .7*ff) & (la <= .95*ff)].any(1)
    offs = []
    for k in range(2):
        mo = [i != k for i in range(2)]; T = min(1600, int(2*np.pi/abs(lay['moons'][1-k]['w'])*60))
        Lk = np.arange(0, T, 8); _, Hk, _ = S.grid(lay, Lk, 6, moon_on=mo); offs.append(Hk.any(1).sum(0))
    best = None; bestany = None
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            if not S.cell_ok(lay, gx, gy): continue
            v = G[:, a, b].copy(); v[Ls < S.START] = False; w, bs = S.runs(v, 0)
            if w == 0: continue
            band = bool(B[bs[0]:bs[1]+1, a, b].any())
            rec = (w*S.LS, int(Ls[bs[0]]), [int(gx), int(gy)], band, int(offs[0][a, b]), int(offs[1][a, b]))
            if offs[0][a, b] == 0 and offs[1][a, b] == 0 and (best is None or rec[0] > best[0]): best = rec
    print(p[0], p[1], 'best_knockout_ok', best, json.dumps(lay), flush=True)
