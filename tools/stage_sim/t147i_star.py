# T147i 기본 해법 고르기 + 별 자리: python t147i_star.py <secs>
import sys, json, time, math, copy, numpy as np, t147i_g as g
c = json.load(open('t147i_c.json')); l = c['l']; S = c['S']; r = np.random.default_rng(5); t0 = time.time(); T = int(round(l['fuel']*60)); I = lambda a, b, n: r.integers(max(0, a), b, n)
m = 1500; Ls = np.arange(0, 3600, 30); X = [Ls, I(0, 160, m), I(3, T+1, m), I(0, 330, m), I(3, T+1, m)]; F_ = g.fl_(X); q = g.go(l, F_); w = q['res'] == 1; V = np.stack([x[w] for x in F_], 1); print('wins', len(V), 'win L', len(set(V[:, 0].tolist()))/len(Ls))
P = sorted([(sum(min(x, 14) for x in b) + 6*min(min(b), 11), b, V[i].tolist()) for i in r.permutation(len(V))[:60] for b in [g.bands(l, V[i].tolist())]], reverse=True, key=lambda x: x[0]); print('base', *P[:5], sep='\n  '); SOL = [int(x) for x in P[0][2]]
q = g.go(l, V.T, trace=True); x = np.array([t[0] for t in q['tr']]); y = np.array([t[1] for t in q['tr']]); f = np.arange(len(x))[:, None]; x[f >= q['fr'][None]] = np.nan; x = x[::2]; y = y[::2]; sg = None
_, B = g.xy(l, SOL); ob = [p['p'] for p in l['planets']] + [l['O'], l['G']]; C = []
for px in np.arange(520, 1550, 18.):
    for py in np.arange(60, 700, 18.):
        if min(math.dist((px, py), o) for o in ob) < 80 or np.hypot(B[:, 0]-px, B[:, 1]-py).min() < 40: continue
        z = np.nanmin(np.hypot(x - px, y - py), 0) < 33; s = z.mean()
        if .14 <= s <= .36: C.append((float(px), float(py), float(s), z))
print('spots', len(C)); out = []
for px, py, s, z in [C[i] for i in r.permutation(len(C))]:
    if time.time() - t0 > float(sys.argv[1]): break
    l2 = dict(l, star=(px, py)); VV = V[z]; b = max(((min(b), sum(min(x, 14) for x in b), b, VV[i].tolist()) for i in r.permutation(len(VV))[:14] for b in [g.bands(l2, VV[i].tolist(), got=True)]), key=lambda x: x[:2]); q2 = g.go(l2, V.T); out.append((b[0], b[1], (px, py), round(float((q2['got'] & (q2['res'] == 1)).mean()), 3), b[2], b[3]))
out.sort(key=lambda x: (-x[0], -x[1])); [print(o) for o in out[:10]]; json.dump(dict(base=P[:5], star=out[:10]), open('t147i_sol.json', 'w'), default=int)
