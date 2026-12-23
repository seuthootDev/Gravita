# T152d: 우회로(답 없이 Goal·본 맵 1 Goal) 칸마다 L·A·N 축 1f 띠 폭. python _t152d_bw.py <in.json>
import sys, json, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]
for m, f in ((0, l['fuel']), (1, l['tf'])):
    Ls = np.arange(0, g.PER, 2); a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 3), np.arange(2, int(round(f*60)) + 1, 2))]
    rs = g.go(l, g.fl_((Ls, a, n, a*0, a*0)), m)['res'].reshape(len(Ls), -1); ws = []
    for i, k in np.argwhere(rs == 1):
        c = [int(Ls[i]), int(a[k]), int(n[k])]; w = []
        for ax in range(3):
            d = np.arange(-8, 9); X = [np.full(17, v) for v in c]; X[ax] = np.maximum(0, X[ax] + d)
            r = g.go(l, (X[0] % g.PER, X[1], X[2], X[0]*0, X[0]*0), m)['res'] == 1; j = 8; lo = hi = j
            while lo > 0 and r[lo-1]: lo -= 1
            while hi < 16 and r[hi+1]: hi += 1
            w.append(hi - lo + 1)
        ws.append(min(w)); print(m, c, w)
    print('mode', m, 'cells', len(ws), 'min band >= 6:', sum(x >= 6 for x in ws), 'max', max(ws) if ws else 0)
