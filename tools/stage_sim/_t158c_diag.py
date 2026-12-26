import numpy as np, t158c_g as g, collections
r = np.random.default_rng(5); n = 0
while n < 8:
    l = g.st0(r)
    if not g.st_bodies(r, l) or not g.st_turrets(r, l): continue
    n += 1; q = g.go(l, [g.LS, 0, 0], 1, 700); c = collections.Counter(q['res'].tolist())
    t = g.tk(l, 1); X = [np.repeat(g.LS, 40), np.tile(np.repeat(np.arange(0, 160, 16), 4), len(g.LS)), np.tile(np.array([3, 12, 21, 30]*10), len(g.LS))]
    X[2] = np.minimum(X[2], t); q2 = g.go(l, X, 1, 700); a = np.isin(q2['res'], (0, 4)).reshape(len(g.LS), 40)
    print('idle', dict(c), ' L-frac with any surviving push', round(a.any(1).mean(), 2), 'tank', t)
