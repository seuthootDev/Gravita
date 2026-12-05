# T31 후보 궤적 그림: 길이 N 몇 개를 얼음 켬(실선)/끔(점선)으로 그린다. 사용: python t31plot.py "<lay>" out.png N1 N2 ...
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sim12 as S
lay = eval(sys.argv[1]); out = sys.argv[2]; Ns = [int(a) for a in sys.argv[3:]]
fig, ax = plt.subplots(figsize=(11.52, 6.48)); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
for p in lay['planets']:
    b, r = S.PLANET[p['cls']][0], S.PLANET[p['cls']][1]
    for rad, st in ((b, '-'), (b+S.FROST_MARGIN, '-'), (r, ':')): ax.add_patch(plt.Circle(p['p'], rad, fill=False, ls=st))
if 'G' in lay: ax.add_patch(plt.Circle(lay['G'], 26, color='g', alpha=.4))
if 'star' in lay: ax.plot(*lay['star'], 'y*', ms=14)
ax.add_patch(plt.Rectangle((688, 480), 440, 82, alpha=.15)); ax.add_patch(plt.Rectangle((690, 570), 438, 62, alpha=.15))
cols = plt.cm.viridis(np.linspace(0, 1, max(len(Ns), 2)))
for c, n in zip(cols, Ns):
    for kw, st in ((dict(), '-'), (dict(ability_on=False), ':')):
        o = S.run(lay, [0], [n], maxf=1500, trace=True, **kw)
        X = [t[0][0] for t in o['tr']]; Y = [t[1][0] for t in o['tr']]
        ax.plot(X, Y, st, color=c, label='N%d %s r%d f%d frost%d' % (n, 'on' if not kw else 'off', o['res'][0], o['fr'][0], o['frost_f'][0]))
ax.legend(fontsize=7); fig.savefig(out, dpi=60)
