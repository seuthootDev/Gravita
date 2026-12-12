# T116e 그림: python t116ex.py out.png L,A1,N1,N2 ...  (env KEY, FULL=1 이면 t116ef 전체 배치)
import os, sys, numpy as np
import sim29 as S
import t116ec as E


def traj(lay, L, A1, N1, N2, maxf=1500):
    o = E.run_L(lay, L, [A1], [A1 + N1], trace=True)
    has, A2b, cf, wf = E.a2_of(o, np.array([A1]), np.array([N1]))
    if has[0] and N2 > 0:
        a2 = int(A2b[0]); o = E.run_L(lay, L, [A1], [A1 + N1], A2=[a2], B2=[a2 + N2], trace=True)
    X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
    return X, Y, int(o['res'][0]), int(o['fr'][0])


def plot(lay, runs, fn):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    W, H = lay.get('wb', (0, 0, 1152, 648))[2:]
    fig, ax = plt.subplots(figsize=(W/90, H/90)); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.set_aspect('equal')
    for p in lay.get('planets', []):
        b, Rr = S.PLANET[p['cls']][:2]; ax.add_patch(plt.Circle(p['p'], b, color='gray')); ax.add_patch(plt.Circle(p['p'], Rr, fill=False, ls=':'))
    for h in lay.get('bh', []): ax.add_patch(plt.Circle(h, S.BH[0], color='k')); ax.add_patch(plt.Circle(h, S.BH[1], fill=False, ls=':', color='purple'))
    for r in lay.get('rail', []): ax.plot(*np.array(r['pts']).T, 'b--')
    for t in lay.get('turret', []):
        a = np.radians(t['aim']); c = {'laser': 'r', 'freeze': 'c', 'tanker': 'g', 'shell': 'm'}[t['kind']]
        ax.plot([t['p'][0], t['p'][0] + np.cos(a)*t['reach']], [t['p'][1], t['p'][1] + np.sin(a)*t['reach']], c, lw=2, alpha=.6)
        ax.add_patch(plt.Circle(t['p'], 18, color=c))
    for k, w in enumerate(lay.get('worm', [])): ax.add_patch(plt.Circle(w['p'], w.get('r', 22), fill=False, color='orange', lw=2)); ax.text(*w['p'], str(k))
    if lay.get('G'): ax.add_patch(plt.Circle(lay['G'], lay.get('GR', 26), color='g', alpha=.4))
    if lay.get('fin'): ax.add_patch(plt.Circle(lay['fin']['p'], lay['fin']['r'], color='y', fill=False))
    if lay.get('star'): ax.add_patch(plt.Circle(lay['star'], 16, color='y'))
    ax.plot(*lay['ship'], 'k^')
    for k, r in enumerate(runs):
        X, Y, res, fr = traj(lay, *r)
        J = np.where(np.hypot(np.diff(X), np.diff(Y)) > 40)[0] + 1
        for s in np.split(np.arange(len(X)), J): ax.plot(X[s], Y[s], 'C%d' % (k % 10), lw=1)
        ax.plot([], [], 'C%d' % (k % 10), label=f'{r} res{res} f{fr}')
    ax.legend(fontsize=7, loc='lower left'); ax.grid(alpha=.3); fig.savefig(fn, dpi=60)


if __name__ == '__main__':
    lay = E.LAY
    if os.environ.get('FULL'):
        import t116ef as F; lay = F.full()
    plot(lay, [tuple(map(int, a.split(','))) for a in sys.argv[2:]], sys.argv[1])
