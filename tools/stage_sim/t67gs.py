# T67 Goal 자리 훑기: 방치 WIN(L 50~110, 220~280), L 180 WIN 길이 폭, 출발 창 근사(L 4프레임). 사용: python t67gs.py x0 x1 y0 y1 step
import sys, numpy as np
from t67c import LAY, run
x0, x1, y0, y1, st = map(int, sys.argv[1:6]); NS = np.arange(0, 73)
for gx in range(x0, x1 + 1, st):
    for gy in range(y0, y1 + 1, st):
        lay = dict(LAY, G=(gx, gy), star=None)
        idle = sum(int(run(lay, [0], [0], L=L, maxf=1500)['res'][0] == 1) for L in list(range(30, 116)) + list(range(220, 290)))
        o = run(lay, np.full(73, 180), 180 + NS, L=180, maxf=1500); w = np.where(o['res'] == 1)[0]
        good = 0; best = 0
        for L in range(0, 360, 4):
            r = run(lay, np.full(73, L), L + NS, L=L, maxf=1500)['res'] == 1
            mr = rr = 0
            for v in r: rr = rr + 1 if v else 0; mr = max(mr, rr)
            good = good + 4 if (mr >= 30 or r[-1]) else 0; best = max(best, good)
        print(gx, gy, 'idle', idle, 'L180 WIN', (int(w.min()), int(w.max()), len(w)) if len(w) else '-', 'win', best, flush=True)
