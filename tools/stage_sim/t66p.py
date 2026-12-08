# T66 Stage 36 궤적 그림: 길이 N별 궤적(소행성·Goal 없이, 경로는 L 무관) + 레일 + 행성 + 소행성 길.
# python t66p.py "<lay>" out.png [step]
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sim16 as S
from sim15 import rail_poly
lay = eval(sys.argv[1]); out = sys.argv[2]; step = int(sys.argv[3]) if len(sys.argv) > 3 else 6
F = int(round(lay['fuel']*60)); Ns = np.arange(0, F+1, step)
l2 = dict(lay, ast=[], G=None)
o = S.run(l2, np.zeros(len(Ns), int), Ns, L=0, maxf=1500, trace=True)
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
fig, ax = plt.subplots(figsize=(11.52, 6.48)); ax.set_xlim(-100, 1252); ax.set_ylim(748, -100); ax.set_aspect('equal')
ax.add_patch(plt.Rectangle((0, 0), 1152, 648, fill=False, ec='k'))
cm = plt.get_cmap('viridis')
for j, N in enumerate(Ns):
    ax.plot(X[:, j], Y[:, j], color=cm(j/len(Ns)), lw=0.8)
    print(N, S.__name__, 'res', int(o['res'][j]), 'fr', int(o['fr'][j]), 'board', int(o['board_f'][j]), 'exit', int(o['exit_f'][j]))
for r in lay.get('rail', []):
    P, cum = rail_poly(r['pts'])[:2] if isinstance(rail_poly(r['pts']), tuple) else (rail_poly(r['pts']), None)
    P = np.asarray(P); ax.plot(P[:, 0], P[:, 1], 'm-', lw=3, alpha=0.4)
for p in lay.get('planets', []):
    b, rr = S.PLANET[p['cls']][:2]
    ax.add_patch(plt.Circle(p['p'], b, color='brown')); ax.add_patch(plt.Circle(p['p'], rr, fill=False, ls=':'))
for a in lay.get('ast', []):
    T = a.get('period', 8); t = np.linspace(0, T, 50)
    ax.plot(a['p'][0]+a['v'][0]*t, a['p'][1]+a['v'][1]*t, 'r--')
if lay.get('G'): ax.add_patch(plt.Circle(lay['G'], 26, color='g', alpha=0.5))
if lay.get('star'): ax.plot(*lay['star'], 'y*', ms=15)
fig.savefig(out, dpi=60)
