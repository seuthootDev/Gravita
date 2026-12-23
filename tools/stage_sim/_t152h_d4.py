# 별 = SOL 길 위(±16), 기본 = SOL 둘레 이기는 변형 중 별을 비켜 가는 것(승리 띠 최대).
import json, math, itertools, numpy as np, t152h_g as h, t152c_g as g, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; SOL = [1956, 12, 17, 50, 40]; SR = float(F.M.STAR_R)
zb = F.run(l, *[[v] for v in SOL], maxf=1000, trace=True); B = np.array([[t[0][0], t[1][0]] for t in zb['tr']])[:int(zb['fr'][0])]
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [w_['p'] for w_ in l['worm']] + [l['G']]
VA = [[SOL[0] + dl, SOL[1] + da, SOL[2] + dn, SOL[3] - da - dn + dg, SOL[4] + d4] for dl, da, dn, dg, d4 in itertools.product((-6, 0, 6), range(-12, 13, 2), (-2, -1, 0, 1, 2), (-8, -4, 0, 4, 8), (-16, 0))]
VA = np.array([v for v in VA if min(v[1:]) >= 0 and v != SOL])
z = F.run(l, *[VA[:, i] for i in range(5)], maxf=1000, trace=True); W = np.where(z['res'] == 1)[0]; print('variants', len(VA), 'win', len(W), flush=True)
x = np.array([t[0] for t in z['tr']])[:, W]; y = np.array([t[1] for t in z['tr']])[:, W]; f = np.arange(len(x))[:, None]; x[f >= z['fr'][W][None]] = np.nan
X = h.X_(l, m=1000, seed=3, step=12); V = g.wins(X, h.Wn(l, X)[0]); zz = F.run(l, *[V[:, i] for i in range(5)], maxf=1000, trace=True)
wx = np.array([t[0] for t in zz['tr']]); wy = np.array([t[1] for t in zz['tr']]); f = np.arange(len(wx))[:, None]; wx[f >= zz['fr'][None]] = np.nan
res = []
for k in range(6, len(B) - 4, 4):
    t = B[k+2] - B[k-2]; n = np.array([-t[1], t[0]]) / (np.hypot(*t) + 1e-9)
    for off in (-16, -8, 0, 8, 16):
        p = B[k] + n*off
        if min(math.dist(p, o_) for o_ in ob) < 70 or not (30 < p[0] < 1570 and 30 < p[1] < 726): continue
        miss = np.nanmin(np.hypot(x - p[0], y - p[1]), 0) > SR + 2
        if miss.any(): res.append((int(miss.sum()), k, off, p.round(1).tolist(), W[miss].tolist()))
print('spots', len(res), flush=True); res.sort(key=lambda r: -r[0])
seen = set(); out = []
for nm, k, off, p, idx in res:
    key = (k // 12, off)
    if key in seen: continue
    seen.add(key)
    sw = float((np.nanmin(np.hypot(wx - p[0], wy - p[1]), 0) < SR).mean())
    if not .3 <= sw <= .95: print("sw", sw, k, off, nm); continue
    l2 = dict(l, star=tuple(p)); sb = g.bands(l2, SOL, got=True)
    if min(sb) < 4: print("sb", sw, k, off, sb); continue
    cs = sorted(idx, key=lambda e: np.abs(VA[e] - SOL).sum())[:10]; best = (0, None, None)
    for e in cs:
        b = g.bands(l2, VA[e].tolist())
        if min(b) > best[0]: best = (min(b), VA[e].tolist(), b)
    out.append((best[0], round(sw, 3), k, off, p, sb, best[1], best[2])); print(out[-1], flush=True)
    if len(out) >= 25: break
out.sort(key=lambda t: -t[0]); json.dump(out, open('_t152h_d4.json', 'w')); print('top', out[:5])
