# T147h 마감 수치. python t147h_fine.py table = 창·끔 비교·아이템 방치·해법 후보 | star = 별 자리와 별 해법 | item = 거성 무효(지름길) 해법
import sys, numpy as np, t147h_g as g, t147h_lay as LY
MF = 1500; l = LY.base(); S = LY.SOL; md = sys.argv[1]
def table(l, n, step): X = g.samples(l, S, n, 9, step); return X, g.res(l, X, maxf=MF) == 1
if md == 'table':
    X, w = table(l, 180000, 3); m = int(w.sum()); A = w.any(1); V = g.wins(X, w); q = g.go(l, V.T, MF); P = lambda a: np.percentile(a, [0, 50, 100]).tolist(); D = lambda l2, Y: g.res(l2, Y, maxf=MF) == 1
    print('eq', g.F.test(l, S)); print('WIN', m, 'Lw', round(float(A.mean()), 3), 'L', X[0][A].tolist(), 'dens', round(m/A.sum()/w.shape[1], 4), 'idle', g.idle(l), 'nocap', int(D(g.nocap(l), X).sum()))
    d1, d2 = D(l, g.z1(X)), D(l, g.z2(X)); print('no push1', int(d1.sum()), 'no push2', int(d2.sum()), 'caps', np.unique(q['cap_n'], return_counts=True), 'used', np.percentile(q['used'], [5, 50, 95]).round(2), 'fr', P(q['fr']), 'a1', P(V[:, 1]), 'N1', P(V[:, 2]), 'a2', P(V[:, 1:4].sum(1)), 'N2', P(V[:, 4]), 'no tail/mag', int((q['mag_f'] == 0).sum()))
    r = np.random.default_rng(1); Y = [np.arange(0, 300, 6), r.integers(0, 330, 4000), r.integers(3, 60, 4000), np.zeros(4000, int), np.zeros(4000, int)]; print('one push anywhere WIN', int(D(l, Y).sum()), '/ 200000')
    print('idle items', g.idle_items(l, 1), flush=True)
    for nm, l2 in g.variants(l).items(): w2 = D(l2, X); print('off', nm, 'keep', round(float((w & w2).sum()/m), 2), 'new', round(float((w2 & ~w).sum()/m), 2), 'Lw', round(float(w2.any(1).mean()), 3), flush=True)
    U = V[(q['used'] < .955) & (q['used'] > .7)]; print('SOL now', g.bands(l, S, MF), *[(b[1:], round(float(g.go(l, b[2], MF)['used'][0]), 2)) for b in g.pick(l, U[np.random.default_rng(0).permutation(len(U))], 60, 1200, maxf=MF)[:5]], sep='\n ')
elif md == 'star':
    X, w = table(l, 120000, 6); V = g.wins(X, w); r = np.random.default_rng(0); V = V[r.permutation(len(V))[:3000]]; q = g.go(l, V.T, MF, trace=True); tr = np.stack([a[:2] for a in q['tr']]); fr = q['fr']; P0 = g.xy(l, S)[1][:, :2]; SR = g.F.M.STAR_R; O = []
    for x in range(420, 1420, 10):
        near = np.abs(tr[:, 0] - x).min(0) < SR
        for y in range(60, 700, 6):
            c = np.array((x, y)); d0 = np.hypot(*(P0 - c).T).min()
            if not 36 < d0 < 120 or min(g.dist(c, z['p']) for z in l['planets']) < 80 or g.dist(c, l['turret'][0]['p']) < 55 or g.dist(c, l['G']) < 70 or g.dist(c, l['sun'][0]['p']) < 170: continue
            d = np.hypot(tr[:, 0][:, near] - x, tr[:, 1][:, near] - y); d[np.arange(len(d))[:, None] >= fr[near][None]] = 1e9; h = np.flatnonzero(near)[d.min(0) < SR - .3]; k = len(h)/len(V)
            if .13 < k < .36: O.append((float(d0), round(k, 3), (float(x), float(y)), h))
    print('cands', len(O), 'wins', len(V)); R = []; step = max(1, len(O)//40)
    for d0, k, c, h in O[::step]:
        lc = dict(l, star=c); W = V[h]; b = g.pick(lc, W, 14, 200, got=True, maxf=MF)[0]; R.append((min(b[1]), round(b[0]), b[1], b[2], c, k, round(d0)))
    print(*sorted(R, reverse=True)[:10], sep='\n')
else:
    X, w = table(l, 60000, 6); lj = g.off(l, 'sun', 0); w1 = g.res(lj, X, maxf=MF) == 1; cl = w1.any(1) & ~w.any(1); print('Lw', w.any(1).mean(), '->', w1.any(1).mean(), 'opened', X[0][cl].tolist()); w1[~cl] = False; V = g.wins(X, w1); q = g.go(lj, V.T, MF); V = V[q['used'] < .95]; V = V[np.random.default_rng(0).permutation(len(V))]
    for b in g.pick(lj, V, 40, 500, maxf=MF)[:4]: a = g.go(l, b[2], MF); print(b[1:], 'used', g.go(lj, b[2], MF)['used'].round(2), 'without item', a['res'], a['fr'])
