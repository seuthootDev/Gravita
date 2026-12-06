# T44 궤적 그림: 계획 (A,N[,L]) 몇 개를 켬(실선) / R 자기장 끔(파선) / X 자기장 끔(점선)으로. 사용: python t44plot.py "<lay>" <R> out.png A,N[,L] ...
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sim12 as S
from t44r import strip
lay = eval(sys.argv[1]); R = int(sys.argv[2]); out = sys.argv[3]; P = [tuple(int(v) for v in a.split(',')) for a in sys.argv[4:]]
fig, ax = plt.subplots(figsize=(11.52, 6.48)); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
for i, p in enumerate(lay['planets']):
    b, r = S.PLANET[p['cls']][:2]; m = S.MAG_MARGIN if p.get('ab') == 'mag' else 0
    ax.add_patch(plt.Circle(p['p'], b, color='navy')); ax.add_patch(plt.Circle(p['p'], b+m, color='y' if i == R else 'r', alpha=.2)); ax.add_patch(plt.Circle(p['p'], r, fill=False, ls=':'))
    ax.text(p['p'][0], p['p'][1], 'R' if i == R else 'X', color='w', ha='center')
if 'G' in lay: ax.add_patch(plt.Circle(lay['G'], 26, color='g', alpha=.4))
if 'star' in lay: ax.plot(*lay['star'], 'y*', ms=14)
ax.plot(*lay['ship'], 'k^')
ax.add_patch(plt.Rectangle((688, 480), 440, 82, alpha=.15)); ax.add_patch(plt.Rectangle((690, 570), 438, 62, alpha=.15)); ax.add_patch(plt.Rectangle((0, 0), 370, 130, alpha=.1))
cols = plt.cm.tab10(np.arange(len(P)))
for c, pl in zip(cols, P):
    a, n = pl[:2]; L = pl[2] if len(pl) > 2 else 0
    for ly, st, nm in ((lay, '-', 'on'), (strip(lay, R), '--', 'Roff'), (strip(lay, 1-R), ':', 'Xoff')):
        o = S.run(ly, [a], [a+n], L=L, maxf=L+1500, trace=True)
        k = o['fr'][0] or None; X = [t[0][0] for t in o['tr']][:k]; Y = [t[1][0] for t in o['tr']][:k]
        ax.plot(X, Y, st, color=c, label='%s %s res=%d' % (pl, nm, o['res'][0]))
ax.legend(fontsize=7); fig.savefig(out, dpi=60)
