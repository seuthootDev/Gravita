import sys, numpy as np, sim32, t127a, t127a_lay as Y
As = np.arange(0, 201, 6); Ns = np.arange(1, 78, 2)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
def allzero(lay):
    for nm, fn, kw in t127a.items81(lay):
        l = fn(lay) if fn else lay
        o = sim32.run(l, AA, AA+NN, L=0, maxf=1200, **kw)
        if (o['res'] == 1).any(): return nm
    return None
rng = np.random.default_rng(int(sys.argv[1])); out = []
avoid = [(Y.G, 140), (Y.PM, 130), (Y.BH, 90), (Y.REFL['p'], 110), (Y.TU[0]['p'], 70), (Y.TU[1]['p'], 70), (Y.SHIP, 120), (Y.WIND['p'], 130)]
for k in range(int(sys.argv[2])):
    p = (float(rng.uniform(250, 1100)), float(rng.uniform(70, 590)))
    if any(np.hypot(p[0]-a[0], p[1]-a[1]) < r for a, r in avoid): continue
    bad = False
    for t in Y.TU:
        tp = np.array(t['p']); d = np.array([np.cos(np.radians(t['aim'])), np.sin(np.radians(t['aim']))])
        al = np.clip((np.array(p)-tp) @ d, 0, t['reach'])
        if np.linalg.norm(tp + d*al - np.array(p)) < 70: bad = True
    if bad: continue
    lay = Y.base(G=Y.G); lay['planets'] = lay['planets'] + [dict(p=p, cls=0)]
    r = allzero(lay)
    print('ZERO' if r is None else 'fail:' + r, np.round(p), round(float(np.hypot(p[0]-Y.G[0], p[1]-Y.G[1]))), flush=True)
