import sys, itertools, numpy as np, sim33
from t132a_h import lay
from sim33 import PLANET
A = np.arange(0, 100, 4); N = np.arange(2, 74, 4)
PA = np.repeat(A, len(N)); PN = np.tile(N, len(A))
def ex(l, abil=True):
    r = sim33.run(l, PA, PA + PN, maxf=700, trace=True, ability_on=abil)
    T = len(r['tr']); X = np.array([r['tr'][t][0] for t in range(T)]); Y = np.array([r['tr'][t][1] for t in range(T)])
    y = np.full(len(PA), np.nan)
    for e in range(len(PA)):
        k = np.argmax(X[:, e] >= 950)
        if X[k, e] >= 950: y[e] = Y[k, e]
    return r, y
rng = np.random.default_rng(int(sys.argv[1])); out = []
import time; t0 = time.time()
while time.time() - t0 < float(sys.argv[2]):
    fc = int(rng.integers(1, 3)); ic = int(rng.integers(0, 2))
    bf, bi = PLANET[fc][0], PLANET[ic][0]; rh, rf = bf + 80, bi + 60
    d = rng.uniform(max(bf + bi + 70, rh + rf - 80), rh + rf - 15)
    a = (d*d + rh*rh - rf*rf) / (2*d)
    fy = 388 - a - rng.uniform(-15, 15); iy = fy + d
    vx = rng.uniform(140, 230); vy = rng.uniform(-25, 25); x = rng.uniform(560, 760)
    kw = dict(sy=388.0, vx=vx, vy=vy, fire=(x, fy), ice=(x + rng.uniform(-40, 40), iy), fc=fc, ic=ic)
    l = lay(**kw)
    rb, yb = ex(l); ro, yo = ex(l, False)
    alive = ~np.isnan(yb)
    if alive.sum() < 40: continue
    diff = alive & (np.isnan(yo) | (np.abs(yb - yo) > 30))
    heat = (rb['res'] == 8).sum(); frost = ((rb['frost_f'] > 10) & ~alive).sum()
    sc = diff.sum() + heat + frost
    out.append((int(sc), int(diff.sum()), int(heat), int(frost), int(alive.sum()), kw))
out.sort(key=lambda t: -t[0])
for o in out[:8]: print(o)
print(len(out))
