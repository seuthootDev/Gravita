# INBOX 93: 폭풍 자리·반경 격자 — 우회 수와 n6
import sys, json, time, itertools, t93fix2_lay as Y, t93fix_loc as Q, t93fix_full as F, t132c_lay as T
x0, x1, y0, y1, st = map(int, sys.argv[1:6]); rs = [float(v) for v in sys.argv[6].split(',')]
t0 = time.time(); res = []
for r in rs:
    for x in range(x0, x1+1, st):
        for y in range(y0, y1+1, st):
            if time.time()-t0 > 270: break
            Y.setup(None, {'storm': [{'p': [x, y], 'r': r}]}); sc = Q.shortcut(Y.S)
            if sc <= 20:
                n6, mx, b = F.ev(tuple(Y.S['E']), lay_kw=dict(G=T.G, pm=T.PM)); res.append((sc, -n6, r, x, y, mx)); print(sc, n6, mx, r, x, y, flush=True)
print(sorted(res)[:10], round(time.time()-t0))
