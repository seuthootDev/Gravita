import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, t132i_lay as T, sim33
l = T.BASE if len(sys.argv) < 3 else json.load(open(sys.argv[2]))
runs = json.loads(sys.argv[1])  # [[L,N1,A2,N2],...]
fig, ax = plt.subplots(figsize=(16, 7.56)); ax.set_xlim(0, l['wb'][2]); ax.set_ylim(l['wb'][3], 0); ax.set_aspect('equal')
from sim22 import PLANET
for p in l.get('planets', []):
    b, r, s, md = PLANET[p['cls']]; c = {'ice': 'c', 'fire': 'r', 'sprite': 'm', 'frb': 'g'}.get(p.get('ab'), 'k')
    ax.add_patch(plt.Circle(p['p'], b, color=c)); ax.add_patch(plt.Circle(p['p'], r, fill=False, color=c, ls=':'))
    if p.get('ab') == 'ice': ax.add_patch(plt.Circle(p['p'], b + 60, fill=False, color='c'))
    if p.get('ab') == 'fire': ax.add_patch(plt.Circle(p['p'], b + 80, fill=False, color='r'))
for g in l.get('geo', []): ax.add_patch(plt.Circle(g['p'], g['r'], fill=False, color='y'))
for t in l.get('turret', []):
    a = np.radians(t['aim']); ax.plot([t['p'][0], t['p'][0] + np.cos(a)*t['reach']], [t['p'][1], t['p'][1] + np.sin(a)*t['reach']], 'g--')
if l.get('G'): ax.add_patch(plt.Circle(l['G'], 26, color='gold'))
if l.get('star'): ax.plot(*l['star'], 'y*', ms=15)
for (L, N1, A2, N2) in runs:
    q, p = T.xy(l, L, N1, A2, N2); ax.plot(p[:, 0], p[:, 1], lw=1); ax.text(p[-1, 0], p[-1, 1], f"{L},{N1},{A2},{N2}:{q['res'][0]} c{q['cap_n'][0]} f{q['fuel'][0]:.2f}", fontsize=7)
fig.savefig(sys.argv[3] if len(sys.argv) > 3 else '../../_tmp/t132i/p.png', dpi=60, bbox_inches='tight')
