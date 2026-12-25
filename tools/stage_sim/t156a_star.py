# T156a 해법 고르기: 기본(연료 ≤ 88%·띠 넓게, 밀기 2 있음) → 별 자리·해법 → 아이템(보유 무효 2·약화 1·역중력 1) 해법. python t156a_star.py <secs> [base|star|item]
import json, time, sys, math, os, numpy as np; os.environ['NO2'] = '1'; import t156a_g as g
o, l, S = json.load(open('t156a_c.json'))[0]; md = sys.argv[2] if len(sys.argv) > 2 else 'all'; t0 = time.time()
X = g.samples(l, S, 24000, 11, 120); w = g.res(l, X) == 1; V = g.wins(X, w); q = g.go(l, V.T); print('wins', len(V), 'Lw', w.any(1).mean().round(3))
def top(l, V, k=40, **kw): return sorted([(min(min(b), 12), sum(min(x, 15) for x in b), b, v) for _, b, v in g.pick(l, V, k, 500, **kw)], key=lambda x: (-x[0], -x[1]))
if md in ('all', 'base'):
    keep = (q['used'] <= .88) & (V[:, 4] >= 5) & (V[:, 0] <= 240); B = top(l, V[keep])[:5]
    for x in B: print('base', x, g.go(l, [[y] for y in x[3]])['used'].round(2))
if md in ('all', 'star'):
    T = g.xy(l, S)[1]; ob = [p['p'] for p in l['planets']] + [l['pulsar'][0]['p'], l['geo'][0]['p'], l['refl'][0]['p'], l['G']]
    V2 = V[np.random.default_rng(1).permutation(len(V))[:3000]]; qq = g.go(l, V2.T, trace=True); x = np.array([t[0] for t in qq['tr']]); y = np.array([t[1] for t in qq['tr']]); fr = np.arange(len(x))[:, None]; x[fr >= qq['fr'][None]] = np.nan; C = []
    for px in np.arange(500, 1500, 10.):
        for py in np.arange(60, 700, 10.):
            if min(math.dist((px, py), p) for p in ob) < 72: continue
            s = float((np.nanmin(np.hypot(x - px, y - py), 0) < g.F.M.STAR_R).mean())
            if .15 <= s <= .35: C.append((px, py, s))
    print('spots', len(C)); out = []; r = np.random.default_rng(0); t1 = time.time()
    for i in r.permutation(len(C)):
        if time.time() - t1 > float(sys.argv[1]): break
        px, py, s = C[i]; l2 = dict(l, star=(px, py)); W = V2[g.go(l2, V2.T)['got']]
        if len(W) < 5: continue
        b = top(l2, W, 30, got=True)[0]; out.append((b[0], b[1], (px, py), round(s, 2), b[2], b[3]))
    out.sort(key=lambda x: (-x[0], -x[1])); [print('star', x) for x in out[:6]]
if md in ('all', 'item'):
    for nm, k, it in [(n, g.key(l, n), 'ability_off') for n in g.VAR] + [(f'p{i}', ('planets', i), it) for i in range(len(l['planets'])) for it in ('gravity_down', 'gravity_invert')]:
        l3 = g.off(l, k, it); w3 = g.res(l3, X) == 1; nw = w3 & ~w
        if nw.sum() < 10: print('item', nm, it, 'new', int(nw.sum())); continue
        Vn = g.wins(X, nw); Vn = Vn[Vn[:, 0] <= 240]; b = top(l3, Vn, 20)[:1]; print('item', nm, it, 'new', int(nw.sum()), 'Lw', w3.any(1).mean().round(2), b)
print(round(time.time() - t0))
