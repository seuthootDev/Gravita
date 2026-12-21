# T147i 별 자리 고운 확인: 자리마다 별 먹는 이긴 입력 중 이웃이 많은 것 30개의 띠. python t147i_star2.py <secs>
import json, time, math, sys, numpy as np, t147i_g as g
c = json.load(open('t147i_c.json')); l = c['l']; r = np.random.default_rng(8); t0 = time.time(); T = int(round(l['fuel']*60)); B0 = [450, 37, 25, 222, 16]; I = lambda a, b, n: r.integers(max(0, a), b, n)
print('G', l['G'], 'base bands', g.bands(l, B0)); m = 5000; X = [np.arange(0, 3600, 45), I(0, 140, m), I(3, T+1, m), I(0, 330, m), I(3, T+1, m)]
V = []
for q in np.array_split(X[0], 8): F_ = g.fl_([q]+X[1:]); w = g.go(l, F_)['res'] == 1; V.append(np.stack([x[w] for x in F_], 1))
V = np.concatenate(V); V = V[r.permutation(len(V))[:3000]]; q = g.go(l, V.T, trace=True); x = np.array([t[0] for t in q['tr']]); y = np.array([t[1] for t in q['tr']]); f = np.arange(len(x))[:, None]; x[f >= q['fr'][None]] = np.nan; _, B = g.xy(l, B0); ob = [p['p'] for p in l['planets']] + [l['O'], l['G']]; print('wins', len(V)); C = []
for px in np.arange(540, 1550, 12.):
    for py in np.arange(60, 700, 12.):
        if min(math.dist((px, py), o) for o in ob) < 76 or np.hypot(B[:, 0]-px, B[:, 1]-py).min() < 38: continue
        z = np.nanmin(np.hypot(x[::2] - px, y[::2] - py), 0) < 33; s = z.mean()
        if not .15 <= s <= .35: continue
        VV = V[z]; sc = np.array([(np.abs(VV[:, 1:] - v[1:]) <= (8, 5, 8, 5)).all(1).sum() for v in VV[:250]]); C.append((int(sc.max()), px, py, float(s), VV[np.argsort(-sc)[:12]]))
C.sort(key=lambda x: -x[0]); print('spots', len(C)); out = []
for n, px, py, s, VV in C[:60]:
    if time.time() - t0 > float(sys.argv[1]): break
    l2 = dict(l, star=(px, py)); b = max(((min(b), sum(min(x, 14) for x in b), b, v.tolist()) for v in VV for b in [g.bands(l2, v.tolist(), got=True)]), key=lambda x: x[:2]); out.append((b[0], b[1], (px, py), round(s, 2), b[2], b[3]))
out.sort(key=lambda x: (-x[0], -x[1])); [print(o) for o in out[:8]]
