import sys, time, numpy as np, sim33, t132b_lay as T, t132b_rs as R, t132b_rs2 as R2
def evalc(c):
    T.SHIP = c['ship']; T.V0 = c['v0']
    l = T.lay(geo=c['geo'], bh=c['bh'], big=c['big']); PER = 2*int(round(c['geo']['flip']*60))
    Ls = range(0, PER, max(1, PER//14)); N1s = range(0, 25, 3); N2s = range(0, 75, 2); D2s = list(range(60, 301, 40))
    H, P = R.cells(l, PER, Ls, N1s, D2s, N2s)
    return R2.score(H, P, c, len(Ls), len(N1s))
rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time()
while time.time() - t0 < float(sys.argv[2]):
    sy = float(rng.uniform(150, 600)); sp = float(rng.uniform(120, 175)); an = float(rng.uniform(-0.25, 0.25))
    ship = (100.0, sy); v0 = (round(sp*np.cos(an), 1), round(sp*np.sin(an), 1))
    geo = dict(p=(float(rng.uniform(360, 580)), float(np.clip(sy + rng.uniform(-110, 110), 90, 660))), r=float(rng.uniform(55, 95)), flip=round(float(rng.uniform(0.7, 1.3)), 2), phase=0.0)
    bh = (float(rng.uniform(620, 1000)), float(rng.uniform(150, 620)))
    big = dict(p=(float(rng.uniform(950, 1320)), float(rng.uniform(150, 620))), cls=2)
    if np.hypot(big['p'][0]-bh[0], big['p'][1]-bh[1]) < 280: continue
    c = dict(ship=ship, v0=v0, geo=geo, bh=bh, big=big)
    o = evalc(c)
    if o and o[0][0] >= 6:
        print(o[0][0], o[:2], 'C', repr({'ship': ship, 'v0': v0, 'geo': dict(p=tuple(round(v, 1) for v in geo['p']), r=round(geo['r'], 1), flip=geo['flip'], phase=0.0), 'bh': tuple(round(v, 1) for v in bh), 'big': dict(p=tuple(round(v, 1) for v in big['p']), cls=2)}), flush=True)
