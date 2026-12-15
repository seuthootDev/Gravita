# 별 후보를 직접 sim (A1 고정) → 별·기본(별 없이) 폭
import sys, os, time, numpy as np, sim33
from _t91q import lay, cube
from _t91ss import score
A1 = int(os.environ.get('A1', 450))
D0 = np.arange(0, 61); N0s = np.arange(1, 13); N1s = np.arange(34, 60)
t = time.time(); out = []
xs = range(*map(int, sys.argv[1].split(','))); ys = range(*map(int, sys.argv[2].split(',')))
for x in xs:
    for y in ys:
        r, sh = cube(lay(star=(float(x), float(y))), D0, N0s, N1s, A1=A1)
        W = (r['res'] == 1).reshape(sh); S = W & r['got'].reshape(sh); U = r['used'].reshape(sh)
        if S.sum() == 0: continue
        ss, si = score(S, (U >= .55) & (U <= .95)); bs, bi = score(W & ~S, (U >= .55) & (U <= .92))
        out.append((min(ss, bs), ss, bs, round(S.sum() / W.sum(), 2), (x, y), tuple(int(v) for v in si), tuple(int(v) for v in bi)))
    if time.time() - t > 250: print('cut at x', x); break
out.sort(key=lambda r: (-r[0], -r[1]))
for r in out[:25]: print(r)
print('time', round(time.time()-t, 1), len(out))
