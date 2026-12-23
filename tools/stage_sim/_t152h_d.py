# T152h 별 (D): 기본 길 곁(기본 길에서 SR+3~SR+40) 자리 중 넓은 표본 별/WIN 0.55~0.85 → 변형 해법(a1·N1·gap ±)이 먹는 띠(got) 최대.
import json, math, sys, itertools, numpy as np, t152h_g as h, t152c_g as g, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; SOL = [1956, 12, 17, 50, 40]; SR = float(F.M.STAR_R)
zb = F.run(l, *[[v] for v in SOL], maxf=1000, trace=True); B = np.array([[t[0][0], t[1][0]] for t in zb['tr']])[:int(zb['fr'][0])]
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [w_['p'] for w_ in l['worm']] + [l['G']]
X = h.X_(l, m=1000, seed=3, step=12); V = g.wins(X, h.Wn(l, X)[0]); print('wins', len(V), flush=True)
zz = F.run(l, *[V[:, i] for i in range(5)], maxf=1000, trace=True)
wx = np.array([t[0] for t in zz['tr']]); wy = np.array([t[1] for t in zz['tr']]); f = np.arange(len(wx))[:, None]; wx[f >= zz['fr'][None]] = np.nan
C = []
for px in np.arange(40, 1560, 8.):
    for py in np.arange(30, 726, 8.):
        d = np.min(np.hypot(B[:, 0] - px, B[:, 1] - py))
        if not (SR + 3 < d < SR + 40) or min(math.dist((px, py), o_) for o_ in ob) < 70: continue
        sw = float((np.nanmin(np.hypot(wx - px, wy - py), 0) < SR).mean())
        if .55 <= sw <= .85: C.append((sw, d, (float(px), float(py))))
print('cand', len(C), flush=True)
VA = [[SOL[0], SOL[1] + da, SOL[2] + dn, SOL[3] + dg, SOL[4]] for da, dn, dg in itertools.product(range(-8, 9, 2), (-2, -1, 0, 1, 2), (-6, -3, 0, 3, 6))]
VA = [v for v in VA if min(v[1:]) >= 0]
out = []
for sw, d, p in sorted(C, key=lambda c: c[1])[:int(sys.argv[1]) if len(sys.argv) > 1 else 60]:
    l2 = dict(l, star=p); q = F.run(l2, *[[v[k] for v in VA] for k in range(5)], maxf=1000)
    ok = np.where((q['res'] == 1) & q['got'])[0]
    best = (0, None, None)
    for e in ok[:6]:
        b = g.bands(l2, VA[e], got=True)
        if min(b) > best[0]: best = (min(b), VA[e], b)
    out.append((best[0], round(sw, 3), round(d, 1), p, best[1], best[2])); print(out[-1], flush=True)
out.sort(key=lambda t: -t[0]); json.dump(out[:30], open('_t152h_d.json', 'w')); print('top', out[:8])
