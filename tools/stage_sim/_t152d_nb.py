import sys, json, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]
for c in [[0,66,44],[10,60,16],[10,0,20]]:
    for ax in range(3):
        d = np.arange(-6, 7); X = [np.full(13, v) for v in c]; X[ax] = np.maximum(0, X[ax] + d)
        r = g.go(l, (X[0], X[1], X[2], X[0]*0, X[0]*0), 0)['res']; print(c, 'axis', ax, ''.join('#' if v == 1 else '.' for v in r))
