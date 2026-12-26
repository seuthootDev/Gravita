import sys, json, copy, time, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; t0 = time.time()
cnt = lambda l_, m, c=1: int((g.grid(l_, m)[3] == c).sum())
print('ans', cnt(l, 2), 'noans', cnt(l, 0), 'origC', cnt(g.worig(l), 2), 'idle2', g.idle(l, 2), 'idle1', g.idle(l, 1), 'b2', g.bands(l, S), round(time.time()-t0))
Ls, a, n, R1 = g.grid(l, 1); print('map1 core', int((R1 == 17).sum()), 'goal1', int((R1 == 1).sum()), 'Lc', round(float((R1 == 17).any(1).mean()), 3), round(time.time()-t0))
