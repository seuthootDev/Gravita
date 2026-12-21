# T147j 기본 해법 출발 L · 별 자리 · 지름길(강화 TGF 무효) 해법 · 아이템 방치. python t147j_star.py [secs]
import sys, json, copy, time, math, numpy as np, t147j_lay as LY, t147j_g as g
c = json.load(open('t147j_c.json')); l, S = c['l'], c['S']; L = LY.base(); t0 = time.time(); B0 = [104, 14, 75, 7]; IT = ('ability_off', 'gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert')
fn = lambda L, got=False: (lambda X: (lambda q: (q['res'] == 1) & (q['got'] if got else True))(LY.run(L, X, 1500)))
o = []
for a in range(0, 900, 10):
    if LY.run(L, [[x] for x in [a] + B0], 1500)['res'][0] == 1: b = g.bands(l, [a] + B0, fn(L)); o.append((min(b), b[0], a, b))
o.sort(key=lambda x: (-min(x[0], 9), -x[1], x[2])); print('base L', o[:5]); SB = [o[0][2]] + B0
X = LY.fine_X(l, S, 120, 2400, 21); q = LY.full(L, X, 1500, 12); w = (q['res'] == 1) & (q['warped'] == 3); V = g.wins(X, w); print('wins', len(V)); V = V[np.random.default_rng(1).permutation(len(V))[:700]]
def tr(V): q = LY.run(L, V.T, 1500, trace=True); x = np.array([t[0] for t in q['tr']]); y = np.array([t[1] for t in q['tr']]); f = np.arange(len(x))[:, None]; x[f >= q['fr'][None]] = np.nan; return x, y
x, y = tr(V); BS = [SB] + [[a] + b for b in ([95, 14, 125, 10], [62, 13, 104, 10], [65, 14, 124, 8]) for a in range(0, 720, 6) if LY.run(L, [[z] for z in [a] + b], 1500)['res'][0] == 1][::4]; BS = [b[2] for b in sorted([(min(q_), sum(min(z, 12) for z in q_), b) for b in BS for q_ in [g.bands(l, b, fn(L))]], reverse=True) if b[0] >= 7][:14]; print('bases', BS)
bx, by = tr(np.array(BS)); ob = np.array([p['p'] for p in L['planets']] + [z['p'] for z in L['worm']] + [z['p'] for z in L['storm']] + [L['G'], L['ship']]); C = []
for px in np.arange(180, 1330, 10.):
    for py in np.arange(50, 706, 6.):
        if np.hypot(*(ob - [px, py]).T).min() < 72: continue
        bd = np.nanmin(np.hypot(bx - px, by - py), 0); bi = int(np.argmax(bd))
        if bd[bi] < 36: continue
        d = np.nanmin(np.hypot(x - px, y - py), 0) < 33; s = d.mean()
        if .14 <= s <= .36: VV = V[d]; sc = np.array([(np.abs(VV[:, 1:] - v[1:]) <= (8, 5, 8, 5)).all(1).sum() for v in VV]); C.append((int(sc.max()) + min(20, int(bd[bi]) - 36)*3, px, py, float(s), VV[np.argsort(-sc)[:10]], bi, round(float(bd[bi]), 1)))
C.sort(key=lambda a: -a[0]); print('spots', len(C)); out = []
for n, px, py, s, VV, bi, bd in C[:60]:
    if time.time() - t0 > float(sys.argv[1] if len(sys.argv) > 1 else 90): break
    L2 = dict(L, star=(px, py)); b = max(((min(b), sum(min(z, 14) for z in b), b, v.tolist()) for v in VV for b in [g.bands(l, v.tolist(), fn(L2, True))]), key=lambda z: z[:2]); out.append((b[0], b[1], (float(px), float(py)), round(s, 2), b[2], b[3], 'base', BS[bi], bd))
out.sort(key=lambda a: (-min(a[0], 9), -a[1])); [print(a) for a in out[:8]]; print(round(time.time() - t0))
bad = {}; Ls = np.arange(0, 3600, 5)
for i, n in enumerate(['tg', 'sj', 'gs', 'mt', 'fl', 'f1', 'f2', 'f3']):
    for it in IT:
        L2 = copy.deepcopy(L); L2['planets'][i]['item'] = it; k = int((LY.run(L2, (Ls, 0, 0, 0, 0), 1500)['res'] == 1).sum())
        if k: bad[n + ':' + it] = k
for i in (2, 5): L2 = copy.deepcopy(L); L2['worm'][i]['item'] = 'ability_off'; k = int((LY.run(L2, (Ls, 0, 0, 0, 0), 1500)['res'] == 1).sum()); bad.update({f'worm{i}': k} if k else {})
print('idle with one item', bad)
X = LY.fine_X(l, S, 120, 1500, 5); w = LY.full(L, X, 1500, 8)['res'] == 1
for nm, i in (('tg', 0), ('sj', 1), ('fl', 4)):
    L2 = copy.deepcopy(L); L2['planets'][i]['item'] = 'ability_off'; v = LY.full(L2, X, 1500, 8); v_ = v['res'] == 1; N = g.wins(X, v_ & ~w); N = N[N[:, 0] < 900] if (N[:, 0] < 900).sum() > 5 else N; print(nm, 'off: Lw', v_.any(1).mean().round(3), 'cells', w.sum(), '->', v_.sum(), 'sols', [b for b in g.pick(l, N, 12, 300, fn(L2))[:3]] if len(N) else '')
