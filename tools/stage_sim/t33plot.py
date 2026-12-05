# T33 궤적 그림: 계획 (A,N) 몇 개를 둘 다 켬(실선)/얼음 끔(파선)/화염 끔(점선)으로. 사용: python t33plot.py "<lay>" out.png A,N A,N ...
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sim12 as S, t33r as R
lay = eval(sys.argv[1]); out = sys.argv[2]; P = [tuple(int(v) for v in a.split(',')) for a in sys.argv[3:]]
fig, ax = plt.subplots(figsize=(11.52, 6.48)); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
for p in lay['planets']:
    b, r = S.PLANET[p['cls']][:2]; m = S.FROST_MARGIN if p['ab'] == 'ice' else S.HEAT_MARGIN; c = 'c' if p['ab'] == 'ice' else 'r'
    ax.add_patch(plt.Circle(p['p'], b, color=c)); ax.add_patch(plt.Circle(p['p'], b+m, color=c, alpha=.15)); ax.add_patch(plt.Circle(p['p'], r, fill=False, ls=':'))
if 'G' in lay: ax.add_patch(plt.Circle(lay['G'], 26, color='g', alpha=.4))
if 'star' in lay: ax.plot(*lay['star'], 'y*', ms=14)
ax.plot(*lay['ship'], 'k^')
ax.add_patch(plt.Rectangle((688, 480), 440, 82, alpha=.15)); ax.add_patch(plt.Rectangle((690, 570), 438, 62, alpha=.15))
cols = plt.cm.tab10(np.arange(len(P)))
for c, (a, n) in zip(cols, P):
    for l, st in ((lay, '-'), (R.strip(lay, 'ice'), '--'), (R.strip(lay, 'fire'), ':')):
        o = S.run(l, [a], [a+n], maxf=1500, trace=True)
        X = [t[0][0] for t in o['tr']][:o['fr'][0] or None]; Y = [t[1][0] for t in o['tr']][:o['fr'][0] or None]
        ax.plot(X, Y, st, color=c, label='%d,%d %s r%d f%d' % (a, n, st, o['res'][0], o['fr'][0]) )
ax.legend(fontsize=7); fig.savefig(out, dpi=70)
