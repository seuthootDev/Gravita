# T147d 확인. python t147d_x.py <c json> eval | plot
import os; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sys, json, numpy as np, t147d_g as g, t147d_g3 as G, t147d_fast as fast, t147d_rob as rob
def grid1(l, step=4, A=np.arange(0, 241, 6), N=np.arange(0, 91, 3), code=17):
    AA, NN = g.mk(A, N); return (fast.res(l, AA, NN, step, 700).reshape(-1, len(A), len(N)) == code), A, N
def glob2(l, code=1, Ls=np.arange(0, 240, 10), tank=48, a=np.arange(0, 241, 15), n=np.arange(4, 41, 6), G_=np.arange(4, 260, 16), N=np.arange(0, 45, 6)):
    P = np.array(np.meshgrid(a, n, G_, N, indexing='ij')).reshape(4, -1); P = P[:, (P[1] + P[3] <= tank)]
    r = G.go(l, P[0], P[1], P[0] + P[1] + P[2], P[3], Ls, 750)['res'].reshape(len(Ls), -1); return r == code, P
def bar(w): return ''.join('#' if x else '.' for x in w)
if __name__ == '__main__':
    c = json.load(open(sys.argv[1])); l1 = g.lay(c, 1); l1['fuel'] = 1.5; l2 = g.lay(c, 2)
    if sys.argv[2] == 'eval':
        W, A, N = grid1(l1); w = W.any((1, 2)); print('main1 w %.3f cells %d idle %d' % (w.mean(), W.sum(), W[:, :, 0].any(1).sum()), bar(w))
        if W.any(): print(' A', A[W.any((0, 2))], 'N', N[W.any((0, 1))])
        for nm, kw in (('sj off', dict(sj='ability_off')), ('no pillars', dict(off=('sj', 's2'))), ('bl off', dict(bl='ability_off'))):
            l = g.lay(c, 1, **kw); l['fuel'] = 1.5; V = grid1(l)[0]; print('  ', nm, 'w %.3f keep %.2f new %.2f' % (V.any((1, 2)).mean(), (V & W).sum()/W.sum(), (V & ~W).sum()/W.sum()))
        W, P = glob2(l2); w = W.any(1); print('main2 w %.3f cells %d' % (w.mean(), W.sum()), bar(w)); k = W.any(0); print(' a', sorted(set(P[0][k])), 'n', sorted(set(P[1][k])), 'gap', sorted(set(P[2][k])), 'N', sorted(set(P[3][k])), 'N2=0', W[:, P[3] == 0].sum())
        for nm, kw in (('sj off', dict(sj='ability_off')), ('no pillars', dict(off=('sj', 's2'))), ('bl off', dict(bl='ability_off')), ('tg off', dict(tg='ability_off')), ('no pulsar', dict(pul=False)), ('no refl', dict(refl=False))):
            V = glob2(g.lay(c, 2, **kw))[0]; print('  ', nm, 'w %.3f keep %.2f new %.2f' % (V.any(1).mean(), (V & W).sum()/W.sum(), (V & ~W).sum()/W.sum()))
        for m, l in ((1, l1), (2, l2)):
            o = fast.run(l, np.array([0]), np.array([0]), np.arange(240), 1500); print('idle', m, dict(zip(*np.unique(o['res'], return_counts=True))), 'last', o['fr'].max())
    else:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        s1, s2 = json.loads(sys.argv[4]), json.loads(sys.argv[5]); f, ax = plt.subplots(figsize=(16, 7.6))
        for k, col in (('sj', 'm'), ('s2', 'm'), ('bl', 'b'), ('tg', 'k'), ('pu', 'c')):
            q = c[k]; r = G.BODY.get(q.get('cls'), 18); ax.add_patch(plt.Circle(q['p'], r, color=col, alpha=.5)); ax.text(*q['p'], k)
            if 'dir' in q:
                d = np.radians(q['dir']); R = (200 + 40*q['cls'])*(0.9 if k == 'bl' else 1.3); ax.plot([q['p'][0], q['p'][0] + R*np.cos(d)], [q['p'][1], q['p'][1] + R*np.sin(d)], col, lw=14, alpha=.25)
            if k == 'tg': ax.add_patch(plt.Circle(q['p'], r + 135, fill=False))
        q = c['rf']; u = np.array([np.cos(q['ang']), np.sin(q['ang'])])*q['len']/2; ax.plot([q['p'][0]-u[0], q['p'][0]+u[0]], [q['p'][1]-u[1], q['p'][1]+u[1]], 'orange', lw=5)
        ax.plot(*c['oh'], 'o', color='orange', ms=20); ax.plot(*c['G'], 'g*', ms=22); ax.plot(*c['S'], 'k>')
        for l, s, col in ((l1, s1 + [900, 0], 'orange'), (l2, s2, 'g')):
            o = G.go(l, s[1], s[2], [s[3]], [s[4]], np.array([s[0]]), 900, True); e = int(o['fr'][0]); X = np.array([t[0][0] for t in o['tr']])[:e]; Y = np.array([t[1][0] for t in o['tr']])[:e]; ax.plot(X, Y, col); print(col, o['res'][0], e, [(int(x), int(y)) for x, y in zip(X[::40], Y[::40])])
        ax.set_xlim(0, 1600); ax.set_ylim(756, 0); f.tight_layout(); f.savefig(sys.argv[3], dpi=60)
