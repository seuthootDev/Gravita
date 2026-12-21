# T147f 마감 수치: 창·끔 비교·아이템 방치·무급유·한 번 밀기·해법/아이템 해법 후보(조작 띠). python t147f_fine.py
import copy, numpy as np, t147f_g as g, t147f_lay as LY
MF = 1500; l = LY.base(); T = g.tk(l); X = g.samples(l, LY.SOL, 150000, seed=9, step=4); K = len(X[1])
def ev(l, X=X): return g.res(l, X, maxf=MF) == 1
def V_(X, i, j): return np.stack([X[0][i], X[1][j], X[2][j], X[3][j], X[4][j]], 1)
w = ev(l); n = w.sum()
def pick(l, w, X=X, k=40, m=1500):
    i, j = np.where(w); V = V_(X, i, j); r = np.random.default_rng(0).permutation(len(V))[:m]
    sc = np.array([(np.abs(V - V[q]) <= (20, 9, 5, 9, 6)).all(1).sum() for q in r]); o = []
    for q in r[np.argsort(-sc)][:k]: b = g.bands(l, V[q].tolist(), MF); o.append((min(b), sum(b), b, V[q].tolist()))
    return sorted(o, key=lambda x: (-x[0], -x[1]))
def info(l, S): q = g.F.run(g.full(l), *[[x] for x in S], maxf=MF); return {k: np.round(np.asarray(q[k], float), 3).tolist() for k in ('res', 'fr', 'used', 'sprite_f', 'peak_heat', 'heat', 'got') if k in q}
if __name__ == '__main__':
    A = w.any(1); print('tank', T, 'WIN', n, 'Lw', A.mean().round(3), 'L', X[0][A].min(), X[0][A].max(), A.sum(), 'dens', (n/A.sum()/K).round(4)); i, j = np.where(w); V = V_(X, i, j)
    q = g.F.run(g.full(l), *V.T, maxf=MF); print('left pct', np.percentile(1 - q['used'], [5, 50, 95]).round(2), 'peak heat', np.percentile(q['peak_heat'], [5, 50, 95]).round(2), 'burn/tank', np.percentile((V[:, 2]+V[:, 4])/T, [0, 50, 100]).round(2), 'frames', np.percentile(q['fr'], [0, 50, 100]))
    print('a1', np.percentile(V[:, 1], [0, 50, 100]), 'n1', np.percentile(V[:, 2], [0, 50, 100]), 'gap', np.percentile(V[:, 3], [0, 50, 100]), 'n2', np.percentile(V[:, 4], [0, 50, 100]))
    print('nofuel keep', ((g.nofuel(l, X) == 1) & w).sum()/n, 'nofuel any', (g.nofuel(l, X) == 1).sum()/n, 'single', g.single(l, X).any(1).mean(), 'idle', g.idle(l), 'idle items', g.idle_items(l, 1))
    for nm, l2 in g.variants(l).items(): w2 = ev(l2); print('off', nm, 'keep', round(float((w & w2).sum()/n), 2), 'new', round(float((w2 & ~w).sum()/n), 2), 'Lw', w2.any(1).mean().round(3), 'single', round(float(g.single(l2, X).any(1).mean()), 2))
    print('SOL', *[(p, info(l, p[3])) for p in pick(l, w)[:4]], sep='\n ')
    for nm, k, i in (('las', 'turret', 0), ('lava', 'planets', 1)):
        lj = g.off(l, k, i); wj = ev(lj); m = wj & ~w; print('ITEM', nm, *[(p, info(lj, p[3])['used'], info(l, p[3])['res']) for p in pick(lj, m, k=20)[:3]], sep='\n ')
