import sys, numpy as np, sim33, t132b_lay as T, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def plot(l, runs, fn, extra=None):
    fig, ax = plt.subplots(figsize=(14.4, 7.56)); ax.set_xlim(0, 1440); ax.set_ylim(756, 0); ax.set_aspect('equal'); ax.set_facecolor('#111')
    for g in l.get('geo', []): ax.add_patch(plt.Circle(g['p'], g['r'], color='g', alpha=.3))
    for b in l.get('bh', []): ax.add_patch(plt.Circle(b, 24, color='m')); ax.add_patch(plt.Circle(b, 300, color='m', fill=False, alpha=.3))
    for p in l['planets']: ax.add_patch(plt.Circle(p['p'], {0: 40, 1: 50, 2: 62}[p['cls']], color='c'))
    if l.get('G'): ax.add_patch(plt.Circle(l['G'], 26, color='y'))
    if l.get('star'): ax.plot(*l['star'], 'y*', ms=15)
    for t in l.get('turret', []):
        a = np.radians(t['aim']); ax.plot([t['p'][0], t['p'][0]+np.cos(a)*t['reach']], [t['p'][1], t['p'][1]+np.sin(a)*t['reach']], 'r-', alpha=.4, lw=3)
    for a in l.get('ast', []):
        P = np.array([sim33.ast_xy(a, f) for f in range(0, 1200, 10)]); ax.plot(P[:, 0], P[:, 1], 'w:', alpha=.3)
    for (L, A, B, A2, B2, col) in runs:
        r = sim33.run(l, [A], [B], A2=[A2], B2=[B2], L=L, maxf=1300, trace=True)
        X = np.array([t[0] for t in r['tr']])[:, 0]; Y = np.array([t[1] for t in r['tr']])[:, 0]; k = r['fr'][0] - L
        ax.plot(X[:k], Y[:k], col, lw=1); ax.text(X[k-1], Y[k-1], str(r['res'][0]), color=col, fontsize=7)
    if extra: extra(ax)
    fig.savefig(fn, dpi=60, bbox_inches='tight')
if __name__ == '__main__':
    G = (1390, 610)
    l = T.lay(geo=dict(p=(439.3, 249.7), r=62.98, flip=0.8, phase=0.0), bh=(782.5, 360.4), big=dict(p=(1286.1, 464.4), cls=2), G=G)
    L = 48; runs = []
    for n2 in range(30, 90, 6): runs.append((L, L+10, L+15, L+150, L+150+n2, 'g' if n2 in (48,) else 'w'))
    for A in [L+69, L+75]: runs.append((L, A, A+72, 0, 0, 'r'))
    plot(l, runs, '_t132b_p.png')
