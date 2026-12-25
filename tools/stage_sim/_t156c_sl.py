import json, time, itertools, numpy as np, t156c_g as G, t152c_g as g
o, l, S = json.load(open('t156c_c.json'))[0]; t0 = time.time(); R = G.F.M.STAR_R
q, TB = G.xy(l, [200, 20, 33, 178, 7]); TB = TB[:int(q['fr'][0])]
best = []
for sp in [(476.0, 242.4), (493.7, 255.3), (458.2, 229.4), (511.5, 268.4), (485, 250), (468, 236)]:
    assert np.hypot(TB[:, 0] - sp[0], TB[:, 1] - sp[1]).min() > R
    ls = dict(l, star=sp)
    P = np.array(list(itertools.product([384, 192, 1104], range(0, 50, 3), range(28, 36), range(130, 200, 4), [5, 7, 9, 12, 20, 30])))
    o_ = G.go(ls, list(P.T)); okm = (o_['res'] == 1) & o_['got']; Pk = P[okm]; print(sp, 'got-wins', len(Pk), flush=True)
    for v in Pk[np.random.default_rng(0).permutation(len(Pk))[:60]]:
        b = g.bands(ls, v.tolist(), got=True); best.append((min(b), sp, b, v.tolist()))
    if time.time() - t0 > 240: break
best.sort(key=lambda z: -z[0]); [print(z) for z in best[:8]]
