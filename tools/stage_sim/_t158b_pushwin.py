# T158b 넷째 바퀴: 층 1·2 연료 F(f)를 주면 본 맵에서 밀어서 블랙홀에 닿는 L 비율(밀기 없는 창과 비교)
import sys, json, copy, time, numpy as np
from t158b_opt import *
o, l, _ = json.load(open(sys.argv[1]))[0]; t0 = time.time()
Ls = np.arange(0, PER, 8); As = np.arange(0, 301, 10)
for Ff in map(int, sys.argv[2:]):
    l2 = copy.deepcopy(l); l2['fu'] = [Ff/60, Ff/60, l['fu'][2]]; Ns = np.arange(3, Ff + 1, 3)
    LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]
    for m in (1, 2):
        idle = (go(l2, [Ls, 0, 0], m)['res'] == 17)
        w = (go(l2, [LL, AA, NN], m)['res'] == 17).reshape(len(Ls), -1)
        print('F', Ff, 'layer', m, 'idle win', round(idle.mean(), 3), 'push-any win', round(w.any(1).mean(), 3), 'push cell frac', round(w.mean(), 3), round(time.time()-t0), flush=True)
