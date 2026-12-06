# T46 궤적 그림 = t43plot + 반사판 선분. 켬(실선)/자기장 끔(파선). 사용: python t46plot.py "<lay>" out.png A,N[,L] ...
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sim12 as S
lay = eval(sys.argv[1]); out = sys.argv[2]; P = [tuple(int(v) for v in a.split(',')) for a in sys.argv[3:]]
fig, ax = plt.subplots(figsize=(11.52, 6.48)); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
for p in lay['planets']:
    b, r = S.PLANET[p['cls']][:2]; m = S.MAG_MARGIN if p.get('ab') == 'mag' else 0
    ax.add_patch(plt.Circle(p['p'], b, color='navy')); ax.add_patch(plt.Circle(p['p'], b+m, color='y', alpha=.2)); ax.add_patch(plt.Circle(p['p'], r, fill=False, ls=':'))
for a in lay.get('ast', []): ax.add_patch(plt.Circle(a['p'], S.AST_R, color='brown'))
if 'G' in lay: ax.add_patch(plt.Circle(lay['G'], 26, color='g', alpha=.4))
if 'star' in lay: ax.plot(*lay['star'], 'y*', ms=14)
ax.plot(*lay['ship'], 'k^')
for r in lay.get('refl', []):
    ux, uy = np.cos(r['ang'])*r['len']/2, np.sin(r['ang'])*r['len']/2; ax.plot([r['p'][0]-ux, r['p'][0]+ux], [r['p'][1]-uy, r['p'][1]+uy], 'k-', lw=3)
ax.add_patch(plt.Rectangle((688, 480), 440, 82, alpha=.15)); ax.add_patch(plt.Rectangle((690, 570), 438, 62, alpha=.15)); ax.add_patch(plt.Rectangle((0, 0), 370, 130, alpha=.1))
cols = plt.cm.tab10(np.arange(len(P)))
for c, pl in zip(cols, P):
    a, n = pl[:2]; L = pl[2] if len(pl) > 2 else 0
    for kw, st in ((dict(), '-'), (dict(ability_on=False), '--')):
        o = S.run(lay, [a], [a+n], L=L, maxf=L+1500, trace=True, **kw)
        k = o['fr'][0] or None; X = [t[0][0] for t in o['tr']][:k]; Y = [t[1][0] for t in o['tr']][:k]
        ax.plot(X, Y, st, color=c, label='%s %s res=%d' % (pl, 'on' if not kw else 'off', o['res'][0]) if True else None)
ax.legend(fontsize=7); fig.savefig(out, dpi=60)
