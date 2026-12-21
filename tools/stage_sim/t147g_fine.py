# T147g 마감 수치. python t147g_fine.py fuel <in.json> <i> = 연료 훑기 | python t147g_fine.py = t147g_lay.py 배치의 창·끔 비교·아이템 방치·해법 후보
import sys, json, copy, numpy as np, t147g_g as g
MF = 1500
def used(l, V): return g.go(l, V.T, MF)[0]
def table(l, S, n, step, full=False):
    X = g.samples(l, S, n, 9, step); w = g.res(l, X, maxf=MF) == 1; A = w.any(1); m = int(w.sum()); K = len(X[1]); d = [round(float((g.drop(l, X, i, MF).any(1) & A).sum()/A.sum()), 3) for i in (1, 3)]
    print('tank', g.tk(l), 'WIN', m, 'Lw', round(float(A.mean()), 3), 'L', X[0][A].tolist() if full else '', 'dens', round(m/A.sum()/K, 4), 'drop', d, 'idle', g.idle(l, 1 if full else 5), flush=True); return X, w, m
if __name__ == '__main__' and len(sys.argv) > 1:
    o, l0, S = json.load(open(sys.argv[2]))[int(sys.argv[3])]
    for f in (.51, .56, .6, .65, .7, .78):
        l = copy.deepcopy(l0); l['fuel'] = f; X, w, m = table(l, S, 54000, 15); V = g.wins(X, w); u = used(l, V)['used']; V1 = V[u < .93]
        print(' fuel', f, 'used pct', np.percentile(u, [2, 25, 50, 75]).round(2), 'share<.93', round(len(V1)/m, 2), [b[1:] for b in g.pick(l, V1, 30, 500)[:2]] if len(V1) else '', flush=True)
elif __name__ == '__main__':
    import t147g_lay as LY; l = LY.base(); S = LY.SOL; X, w, m = table(l, S, 180000, 6, True); V = g.wins(X, w); q = used(l, V); A = w.any(1); Ls = X[0][A]
    print('used', np.percentile(q['used'], [5, 50, 95]).round(2), 'frames', np.percentile(q['fr'], [0, 50, 100]), 'a1', np.percentile(V[:, 1], [0, 50, 100]), 'N1', np.percentile(V[:, 2], [0, 50, 100]), 'd3', np.percentile(V[:, 5], [0, 50, 100]), 'N3', np.percentile(V[:, 6], [0, 50, 100]), 'bypass', round(float((q['exit_f'] < 0).mean()), 3))
    print('idle items', g.idle_items(l, 3), flush=True)
    for nm, l2 in g.variants(l).items(): w2 = g.res(l2, X, maxf=MF) == 1; print('off', nm, 'keep', round(float((w & w2).sum()/m), 2), 'new', round(float((w2 & ~w).sum()/m), 2), 'Lw', round(float(w2.any(1).mean()), 3), flush=True)
    U = V[(q['used'] < .95) & (q['used'] > .55)]; print('SOL', *[(b[1:], g.absS(l, b[2], MF)) for b in g.pick(l, U[np.random.default_rng(0).permutation(len(U))], 60, 1200, maxf=MF)[:5]], sep='\n ')
