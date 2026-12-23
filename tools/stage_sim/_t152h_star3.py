import json, math, numpy as np, t152h_g as h, t152c_g as g, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; SOL = [1956, 12, 17, 50, 40]; SR = float(F.M.STAR_R)
zb = F.run(l, *[[v] for v in SOL], maxf=1000, trace=True); B = np.array([[t[0][0], t[1][0]] for t in zb['tr']])
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [w_['p'] for w_ in l['worm']] + [l['G']]; out = []
X = h.X_(l, m=1000, seed=3, step=12); V = g.wins(X, h.Wn(l, X)[0]); zz = F.run(l, *[V[:, i] for i in range(5)], maxf=1000, trace=True)
wx = np.array([t[0] for t in zz['tr']])[::2]; wy = np.array([t[1] for t in zz['tr']])[::2]; f = np.arange(len(wx))[:, None]*2; wx[f >= zz['fr'][None]] = np.nan
import itertools
for a1, n1, a2, n2 in itertools.product((0, 4, 8, 16, 20, 24, 30), (12, 14, 16, 18), (60, 70, 76, 80, 84, 95), (16, 24, 32)):
            s = [SOL[0], a1, n1, a2 - a1 - n1, n2]
            if s[3] < 0: continue
            z = F.run(l, *[[v] for v in s], maxf=1000, trace=True)
            if z['res'][0] != 1: continue
            P = np.array([[t[0][0], t[1][0]] for t in z['tr']])
            for k in range(0, len(P), 12):
                p = P[k]
                if np.min(np.hypot(*(B - p).T)) < SR + 6 or min(math.dist(p, o_) for o_ in ob) < 80: continue
                l2 = dict(l, star=(float(p[0]), float(p[1]))); b = g.bands(l2, s, got=True); m = min(b[:4] + [b[4] + 4])
                if m >= 3:
                    sw = float((np.nanmin(np.hypot(wx - p[0], wy - p[1]), 0) < SR).mean()); out.append((m, round(sw, 3), p.round(1).tolist(), s, b)); print(out[-1], flush=True)
out.sort(key=lambda t: -t[0]); json.dump(out[:20], open('t152h_star3.json', 'w')); print('n', len(out))
