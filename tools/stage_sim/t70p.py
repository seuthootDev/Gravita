# T70 궤적 그림: python t70p.py out.png "A,N A,N ..."  (A = 내림 기준), env T70/T70C
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sim16 import run
from t70c import LAY, EX, L0
from sim16 import rail_poly
plans = [tuple(int(v) for v in s.split(',')) for s in sys.argv[2].split()]
fig, ax = plt.subplots(figsize=(14, 7.56)); ax.set_xlim(0, 1400); ax.set_ylim(756, 0); ax.set_aspect('equal')
poly, _ = rail_poly(LAY['rail'][0]['pts']); ax.plot(poly[:, 0], poly[:, 1], 'c-', lw=3, alpha=.4)
for p in LAY['planets']: ax.add_patch(plt.Circle(p['p'], 50 if p['cls'] == 1 else 62, color='b', alpha=.5)); ax.add_patch(plt.Circle(p['p'], 240 if p['cls'] == 1 else 280, fill=False, color='b', alpha=.3))
for g in LAY['geo']: ax.add_patch(plt.Circle(g['p'], g['r'], color='g', alpha=.2))
for r in LAY['refl']:
    u = np.array([np.cos(r['ang']), np.sin(r['ang'])])*r['len']/2; ax.plot([r['p'][0]-u[0], r['p'][0]+u[0]], [r['p'][1]-u[1], r['p'][1]+u[1]], 'w-', lw=4, color='orange')
ax.add_patch(plt.Circle(LAY['G'], 26, color='gold'))
if LAY.get('star'): ax.plot(*LAY['star'], 'y*', ms=15)
for a, n in plans:
    o = run(LAY, [EX+a], [EX+a+n], L=L0, maxf=L0+2000, trace=True)
    X = [t[0][0] for t in o['tr']]; Y = [t[1][0] for t in o['tr']]
    ax.plot(X, Y, '-', label=f'A{a} N{n} res{o["res"][0]} fr{o["fr"][0]}')
    k = [i for i in range(len(X)) if EX+a <= i < EX+a+n]
    ax.plot([X[i] for i in k], [Y[i] for i in k], 'r.', ms=3)
ax.legend(); plt.savefig(sys.argv[1], dpi=60)
