# T152h 별 (D) 137 방식: 튼튼한 해법 SOL = 별 해법(별을 그 길 위/곁에), 몇 f 달린 변형 = 기본 해법(별 안 먹음, 승리 띠 ≥ 6).
import json, math, sys, itertools, numpy as np, t152h_g as h, t152c_g as g, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; SOL = [1956, 12, 17, 50, 40]; SR = float(F.M.STAR_R)
zb = F.run(l, *[[v] for v in SOL], maxf=1000, trace=True); B = np.array([[t[0][0], t[1][0]] for t in zb['tr']])[:int(zb['fr'][0])]
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [w_['p'] for w_ in l['worm']] + [l['G']]
X = h.X_(l, m=1000, seed=3, step=12); V = g.wins(X, h.Wn(l, X)[0])
zz = F.run(l, *[V[:, i] for i in range(5)], maxf=1000, trace=True)
wx = np.array([t[0] for t in zz['tr']]); wy = np.array([t[1] for t in zz['tr']]); f = np.arange(len(wx))[:, None]; wx[f >= zz['fr'][None]] = np.nan
VA = [[SOL[0], SOL[1] + da, SOL[2] + dn, SOL[3] - da - dn + dg, SOL[4]] for da, dn, dg in itertools.product(range(-12, 13, 2), (-2, -1, 0, 1, 2), (-8, -4, 0, 4, 8))]
VA = [v for v in VA if min(v[1:]) >= 0 and v != SOL]
C = []
for k in range(4, len(B) - 4, 6):
    t = B[k+2] - B[k-2]; n = np.array([-t[1], t[0]]) / (np.hypot(*t) + 1e-9)
    for off in (-24, -16, -8, 0, 8, 16, 24):
        p = B[k] + n*off
        if min(math.dist(p, o_) for o_ in ob) < 70 or not (30 < p[0] < 1570 and 30 < p[1] < 726): continue
        sw = float((np.nanmin(np.hypot(wx - p[0], wy - p[1]), 0) < SR).mean())
        if .6 <= sw <= .8: C.append((sw, k, off, (float(p[0]), float(p[1]))))
print("cand", len(C), sorted(set((c[1], c[2]) for c in C)), flush=True); out = []
for sw, k, off, p in C[::max(1, len(C)//int(sys.argv[1]))]:
    l2 = dict(l, star=p); sb = g.bands(l2, SOL, got=True)
    if min(sb) < 6: continue
    q = F.run(l2, *[[v[i] for v in VA] for i in range(5)], maxf=1000); cand = [VA[e] for e in np.where((q['res'] == 1) & ~q['got'])[0]]
    best = (0, None, None)
    for v in sorted(cand, key=lambda v: sum(abs(a - b) for a, b in zip(v, SOL)))[:8]:
        b = g.bands(l2, v)
        if min(b) > best[0]: best = (min(b), v, b)
    out.append((min(best[0], min(sb)), round(sw, 3), k, off, p, sb, best[1], best[2])); print(out[-1], flush=True)
out.sort(key=lambda t: -t[0]); json.dump(out[:30], open('_t152h_d2.json', 'w')); print('top', out[:6])
