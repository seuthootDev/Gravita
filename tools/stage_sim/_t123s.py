import sys, json, numpy as np
from sim9m import run
from t39s2 import runs
lay = json.loads(sys.argv[1]); L0, L1 = int(sys.argv[2]), int(sys.argv[3])
Ls = np.arange(L0, L1+1, 2)
r = run(lay, Ls, Ls, Ls+10**6, trace=True, maxf=L1+400)
X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']])  # [frame, n]
win = r['res'] == 1; fr = r['fr']
mask = np.arange(X.shape[0])[:, None] + (X.shape[0]*0) < (fr - (r['fr']*0))[None, :]  # rough: before end
out = []
for gx in range(160, 1000, 10):
    for gy in range(80, 600, 10):
        if gx > 650 and gy > 440: continue
        d = np.hypot(X-gx, Y-gy); hit = ((d < 34) & mask).any(0) & win
        if not hit.any() or hit.all(): continue
        for side in ('early', 'late'):
            w, bs = runs(hit, 0)
            if w*2 >= 30:
                s, e = int(Ls[bs[0]]), int(Ls[bs[1]])
                if (side == 'early' and s == Ls[0]) or (side == 'late' and e == Ls[-1]):
                    out.append((w*2, side, s, e, gx, gy, int(hit.sum()*2)))
out.sort(reverse=True)
seen = set()
for o in out:
    if o[1] in seen and len(seen) > 1: pass
    print(o)
    if len([1 for _ in seen]) > 40: break
