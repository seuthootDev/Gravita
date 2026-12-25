# T158b 셋째 바퀴: 촘촘한 격자에서 층 3 방치·◆ 없이·● 없이 이긴 칸 셈. python _t158b_fine.py <in.json> <Lstep> <Astep> <Nstep> [L0 L1]
import sys, json, time, numpy as np
from t158b_opt import *
o, l, _ = json.load(open(sys.argv[1]))[0]; sL, sA, sN = map(int, sys.argv[2:5]); L0, L1 = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, PER)
t0 = time.time(); i3 = int((go(pl(l), [np.arange(PER), 0, 0], 3)['res'] == 1).sum()); print('idle wins (L step 1)', i3, flush=True)
LL, AA, NN = [x.ravel() for x in np.meshgrid(np.arange(L0, L1, sL), np.arange(0, 175, sA), np.arange(3, tk(l, 3) + 1, sN), indexing='ij')]
for nm, kw in (('noA', dict(elA=None)), ('noB', dict(elB=None))):
    w = go(pl(l), [LL, AA, NN], 3, **kw)['res'] == 1; print(nm, int(w.sum()), '/', len(LL), [(int(a), int(b), int(c)) for a, b, c in zip(LL[w], AA[w], NN[w])][:8], round(time.time() - t0), flush=True)
