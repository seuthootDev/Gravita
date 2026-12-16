# 밀기 하나 궤적 그림: python _t132i_p1.py <lay.json> '[[L,A,N],...]' out.png
import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, t132i_s3 as S3
from sim22 import PLANET
l = json.load(open(sys.argv[1])); runs = json.loads(sys.argv[2])
fig, ax = plt.subplots(figsize=(16, 7.56)); ax.set_xlim(0, l['wb'][2]); ax.set_ylim(l['wb'][3], 0); ax.set_aspect('equal')
for p in l['planets']:
    b, r, s, md = PLANET[p['cls']]; c = {'ice': 'c', 'fire': 'r', 'sprite': 'm', 'frb': 'g'}.get(p.get('ab'), 'k')
    ax.add_patch(plt.Circle(p['p'], b, color=c)); ax.add_patch(plt.Circle(p['p'], r, fill=False, color=c, ls=':'))
for g in l['geo']: ax.add_patch(plt.Circle(g['p'], g['r'], fill=False, color='y'))
for t in l['turret']:
    a = np.radians(t['aim']); ax.plot([t['p'][0], t['p'][0] + np.cos(a)*t['reach']], [t['p'][1], t['p'][1] + np.sin(a)*t['reach']], 'g--')
ax.add_patch(plt.Circle(l['G'], 26, color='gold'))
if l.get('star'): ax.plot(*l['star'], 'y*', ms=15)
for (L, A, N) in runs:
    q, p = S3.tr(l, L, A, N); ax.plot(p[:, 0], p[:, 1], lw=1); k = min(A, len(p) - 1); k2 = min(A + N, len(p) - 1)
    ax.plot(p[k:k2, 0], p[k:k2, 1], lw=3)
    ax.text(p[-1, 0], p[-1, 1], f"{L},{A},{N}:{q['res'][0]} c{q['cap_n'][0]} s{q['sprite_f'][0]} f{q['fuel'][0]:.2f}", fontsize=8)
fig.savefig(sys.argv[3], dpi=50, bbox_inches='tight')
