# T152g 4th: star spots splitting wins along push 2 (gap, N2) and push 1 length N1; then full bands for star (got) and base (not got).
import sys, json, math, time, numpy as np, t152g_g as f
g = f.g; o, l, S = json.load(open('t152g_c.json'))[0]; TK = f.tk(l); t0 = time.time()
a1s, n1s, gs, n2s = np.meshgrid([126], np.arange(3, TK + 1), np.arange(0, 200, 2), np.arange(3, TK + 1), indexing='ij')
P = np.stack([a.ravel() for a in (a1s, n1s, gs, n2s)], 1); X = [np.full(len(P), 260)] + [P[:, i] for i in range(4)]
q = f.go(l, X); win = q['res'] == 1; P = P[win]; print('TK', TK, 'wins', len(P), flush=True)
X = [np.full(len(P), 260)] + [P[:, i] for i in range(4)]; q = f.go(l, X, trace=True)
x = np.array([t[0] for t in q['tr']]); y = np.array([t[1] for t in q['tr']]); fr = np.arange(len(x))[:, None]; x[fr >= q['fr'][None]] = np.nan
ob = [p['p'] for p in l['planets']] + [l['G'], l['sun'][0]['p']] + [t['p'] for t in l['turret']] + [f.dep_c(t) for t in l['turret'][:2]]
R = g.F.M.STAR_R; C = []
for px in np.arange(60, 1540, 10.):
    for py in np.arange(50, 700, 10.):
        if min(math.dist((px, py), p) for p in ob) < 72 or math.dist((px, py), l['sun'][0]['p']) < 170: continue
        h = np.nanmin(np.hypot(x - px, y - py), 0) < R; s = h.mean()
        if .3 <= s <= .9: C.append((px, py, s, h))
print('spots', len(C), flush=True)
def cen(Q):  # most central point of a set (max neighbours)
    sc = [(np.abs(Q - v) <= (0, 3, 6, 3)).all(1).sum() for v in Q]; return Q[int(np.argmax(sc))]
out = []
for i in np.random.default_rng(0).permutation(len(C)):
    if time.time() - t0 > float(sys.argv[1]): break
    px, py, s, h = C[i]; l2 = dict(l, star=(px, py)); sv = [260] + cen(P[h]).tolist(); bv = [260] + cen(P[~h]).tolist()
    sb = g.bands(l2, sv, got=True); bb = g.bands(l2, bv); bg = bool(f.go(l2, [[v] for v in bv])['got'][0])
    out.append((min(min(sb), min(bb)), (px, py), round(s, 2), sb, sv, bb, bv, bg))
out.sort(key=lambda z: -z[0]); [print(z) for z in out[:10]]
