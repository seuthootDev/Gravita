import sys, time, numpy as np, sim33
d = np.load('_t132b_full.npz'); rows = d['rows']; X = d['X']; Y = d['Y']; F = d['F']; I = d['I']
empty = rows[:, 4] > 0.995; nW = len(rows)
def kills(ast):
    dead = np.zeros(nW, bool)
    for a in ast:
        t = F*(1/60) + a['phase']; t = np.mod(t, a['period'])
        ax = a['p'][0] + a['v'][0]*t; ay = a['p'][1] + a['v'][1]*t
        hit = (X-ax)**2 + (Y-ay)**2 < 15.0**2
        dead[np.unique(I[hit])] = True
    return dead
def mk(p0, v, per, k):
    return [dict(p=p0, v=v, period=per, phase=per*i/k) for i in range(k)]
if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); best = []
    BIG = (1025.1, 423.8); BH = (766.4, 639.4); G = (1280, 440)
    while time.time() - t0 < float(sys.argv[2]):
        k = int(rng.integers(2, 5)); sp = rng.uniform(30, 90); ang = rng.uniform(0, 2*np.pi); per = rng.uniform(5, 14)
        mid = (rng.uniform(850, 1420), rng.uniform(30, 730)); Lh = sp*per/2
        p0 = (mid[0] - np.cos(ang)*Lh, mid[1] - np.sin(ang)*Lh); v = (np.cos(ang)*sp, np.sin(ang)*sp)
        s = np.linspace(0, 1, 50); px = p0[0] + v[0]*per*s; py = p0[1] + v[1]*per*s
        if np.min(np.hypot(px-BIG[0], py-BIG[1])) < 95 or np.min(np.hypot(px-BH[0], py-BH[1])) < 60 or np.min(np.hypot(px-G[0], py-G[1])) < 50: continue
        ast = mk(p0, v, per, k); dead = kills(ast)
        ek = dead[empty].mean(); bk = dead[~empty].mean()
        okL = len(set(rows[~dead & ~empty, 0]))
        sc = ek - bk
        if bk <= 0.4 and ek >= 0.4: best.append((round(sc, 3), round(ek, 2), round(bk, 2), okL, k, tuple(np.round(p0, 1)), tuple(np.round(v, 1)), round(per, 2)))
    best.sort(key=lambda t: -t[0])
    for b in best[:10]: print(b)
