# T152a 해법 고르기: 기본(셋째 발 뒤 건넘·연료 ≤ 90%·띠 넓게) → 별 자리·해법 → 혜성 무효 지름길. python t152a_star.py <secs>
import json, time, sys, math, numpy as np, t152a_g as g, t152a_fine as f
o, l, S = json.load(open('t152a_c.json'))[0]; t0 = time.time(); X = f.Xw(l, 8, 24000, 4)
def V_of(l): return g.wins(X, f.W_(l, X))
def top(l, V, k=60, **kw): return sorted([(min(min(b), 12), sum(min(x, 15) for x in b), b, v) for _, b, v in g.pick(l, V, k, 500, **kw)], key=lambda x: (-x[0], -x[1]))
V = V_of(l); q = g.go(l, V.T); age, _ = f.cross_age(l, V); keep = (age >= 162) & (age < 215) & (q['used'] <= .88); print('wins', len(V), 'base cand', keep.sum(), 'N2 hist', np.histogram(V[:, 4], [0, 3, 4, 5, 6, 8, 20])[0], 'N1', np.histogram(V[:, 2], [0, 8, 10, 12, 14, 16, 18, 20])[0]); keep &= V[:, 4] >= 5
B = [x for x in top(l, V[keep])][:6]; [print('base', x, g.go(l, [[y] for y in x[3]])['used'].round(2)) for x in B]; B0 = [192, 21, 17, 169, 8]  # 연사 줄 앞에서 미는 해법
_, T = g.xy(l, B0); ob = [l['planets'][0]['p'], l['charger'][0], l['pulsar'][0]['p'], l['G']]; V2 = V[np.random.default_rng(1).permutation(len(V))[:3500]]; q = g.go(l, V2.T, trace=True); x = np.array([t[0] for t in q['tr']]); y = np.array([t[1] for t in q['tr']]); fr = np.arange(len(x))[:, None]; x[fr >= q['fr'][None]] = np.nan; C = []
for px in np.arange(880, 1400, 8.):
    for py in np.arange(50, 560, 8.):
        if min(math.dist((px, py), p) for p in ob) < 72 or np.hypot(T[:, 0]-px, T[:, 1]-py).min() < 40: continue
        s = float((np.nanmin(np.hypot(x - px, y - py), 0) < g.F.M.STAR_R).mean())
        if .14 <= s <= .36: C.append((px, py, s))
t0 = time.time(); print('spots', len(C)); out = []; r = np.random.default_rng(0)
for i in r.permutation(len(C)):
    if time.time() - t0 > float(sys.argv[1]): break
    px, py, s = C[i]; l2 = dict(l, star=(px, py)); W = V2[g.go(l2, V2.T)['got']]
    if len(W) < 5: continue
    b = top(l2, W, 40, got=True)[0]; out.append((b[0], b[1], (px, py), round(s, 2), b[2], b[3]))
out.sort(key=lambda x: (-x[0], -x[1])); [print('star', x) for x in out[:6]]
sys.exit() if len(sys.argv) > 2 else None; lc = g.off(l, 'cs'); Vc = V_of(lc); Vc = Vc[g.go(l, Vc.T)['res'] != 1]; Vc = Vc[~np.isin(Vc[:, 0], np.unique(V[:, 0]))]; print('item cand', len(Vc)); [print('item', x) for x in top(lc, Vc)[:3]]
