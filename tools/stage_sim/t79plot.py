# T79 궤적 그림: python t79plot.py out.png "L,N1,N2" ...  (env T79 = 배치)
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from t79c import LAY, lay_at, BF
from t79star import go_tr
from sim9 import PLANET
fig, ax = plt.subplots(figsize=(14, 7.56)); ax.set_xlim(0, 1400); ax.set_ylim(756, 0); ax.set_aspect('equal')
for p in LAY['planets']:
    b, r = PLANET[p['cls']][0], PLANET[p['cls']][1]
    ax.add_patch(plt.Circle(p['p'], b, color='purple')); ax.add_patch(plt.Circle(p['p'], r, fill=False, ls='--', color='purple'))
for c in LAY.get('charger', []): ax.add_patch(plt.Circle(c, 20, color='orange'))
w = LAY['wind'][0]; ax.plot(*w['p'], 'c^', ms=14)
from sim18 import rail_poly
for r in LAY['rail']: poly, _ = rail_poly(r['pts']); ax.plot(poly[:, 0], poly[:, 1], 'y-', lw=4)
ax.add_patch(plt.Circle(LAY['G'], 26, color='green'))
if LAY.get('star'): ax.plot(*LAY['star'], 'y*', ms=18)
for s in sys.argv[2:]:
    L, n1, n2 = map(int, s.split(',')); o = go_tr(lay_at(LAY, L), np.array([n1]), np.array([n2]))
    tr = np.array([(t[0][0], t[1][0]) for t in o['tr']]); ax.plot(tr[:, 0], tr[:, 1], lw=1.5, label=f'{s} res {int(o["res"][0])}')
ax.legend(); fig.savefig(sys.argv[1], dpi=60)
