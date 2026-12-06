# T40 L별 WIN 길이 프로필: python t40p.py "<lay>" L0 L1 step
import sys, numpy as np, t40 as T
lay = eval(sys.argv[1]); L0, L1, st = map(int, sys.argv[2:5])
m = T.measure(lay, L0, L1)
for i in range(0, len(m['Ls']), st):
    w = m['W'][i]; idx = np.nonzero(w)[0]
    print(m['Ls'][i], 'n', len(idx), 'runs', T.runs(m['lens'], w)[:4], 'hold', bool(w[-1]), 'star', int((w & m['G'][i]).sum()))
