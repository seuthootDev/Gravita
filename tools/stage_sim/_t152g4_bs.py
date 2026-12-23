# T152g 4th round: per star spot (star/WIN SMIN..SMAX) -> best star solution (got wins) + best base solution (non-got wins). python _t152g4_bs.py <secs>
import sys, os, json, time, math, numpy as np, t152g_g as f
g = f.g; o, l, S = json.load(open('t152g_c.json'))[0]; TK = f.tk(l); t0 = time.time(); secs = float(sys.argv[1])
r = np.random.default_rng(11); m = 3000; I = lambda a, b: r.integers(a, b, m); X = [np.arange(0, f.PER, 4), I(0, 160), I(3, TK + 1), I(0, 320), I(3, TK + 1)]
w = np.concatenate([f.go(l, g.fl_([x] + list(X[1:])))['res'].reshape(len(x), -1) for x in np.array_split(X[0], 8)]) == 1
V = g.wins(X, w); V2 = V[np.random.default_rng(1).permutation(len(V))[:3000]]
q = f.go(l, V2.T, trace=True); x = np.array([t[0] for t in q['tr']]); y = np.array([t[1] for t in q['tr']]); fr = np.arange(len(x))[:, None]; x[fr >= q['fr'][None]] = np.nan
ob = [p['p'] for p in l['planets']] + [l['G'], l['sun'][0]['p']] + [t['p'] for t in l['turret']] + [f.dep_c(t) for t in l['turret'][:2]]
C = []
for px in np.arange(60, 1540, 10.):
    for py in np.arange(50, 700, 10.):
        if min(math.dist((px, py), p) for p in ob) < 72 or math.dist((px, py), l['sun'][0]['p']) < 170: continue
        s = float((np.nanmin(np.hypot(x - px, y - py), 0) < g.F.M.STAR_R).mean())
        if float(os.environ.get('SMIN', .55)) <= s <= float(os.environ.get('SMAX', .85)): C.append((px, py, s))
print('wins', len(V), 'spots', len(C), flush=True)
def top(l, V, k, **kw): return sorted([(min(min(b), 12), sum(min(z, 15) for z in b), b, v) for _, b, v in g.pick(l, V, k, 400, **kw)], key=lambda z: (-z[0], -z[1]))
out = []
for i in np.random.default_rng(0).permutation(len(C)):
    if time.time() - t0 > secs: break
    px, py, s = C[i]; l2 = dict(l, star=(px, py)); got = f.go(l2, V2.T)['got']
    if got.sum() < 5 or (~got).sum() < 5: continue
    st = top(l2, V2[got], 20, got=True)[0]; bs = top(l2, V2[~got], 20)[0]
    # base must not collect star
    bg = bool(f.go(l2, [[v] for v in bs[3]])['got'][0])
    out.append((min(st[0], bs[0]), (px, py), round(s, 2), st[2], st[3], bs[2], bs[3], bg)); print(out[-1], flush=True)
out.sort(key=lambda z: -z[0]); print('BEST'); [print(z) for z in out[:8]]
