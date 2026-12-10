# T92 배치 그림(궤적 N별, L 고정). 사용: T92='<json>' python t92plot.py <L> <out.png> [N,...]
import os, sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sim20 import run
from sim9 import PLANET
from t92g import with_phase
LAY = json.loads(os.environ['T92']); L = int(sys.argv[1]); NF = int(round(LAY['fuel']*60))
Ns = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else list(range(0, NF + 1, 6))
o = run(dict(with_phase(LAY, L), star=None), np.zeros(len(Ns), int), np.array(Ns), L=0, maxf=1300, trace=True)
fig, ax = plt.subplots(figsize=(11.52, 6.48), dpi=80); ax.set_xlim(0, 1152); ax.set_ylim(648, 0); ax.set_aspect('equal')
for p in LAY['planets']:
    b, r = PLANET[p['cls']][:2]; c = 'm' if p['ab'] == 'magnetar' else 'b'
    ax.add_patch(plt.Circle(p['p'], b, color=c)); ax.add_patch(plt.Circle(p['p'], r, fill=False, ls=':', color=c))
    if p['ab'] == 'magnetar': ax.add_patch(plt.Circle(p['p'], b + 60, fill=False, color='m'))
    if p['ab'] == 'blue':
        d = np.radians(p['dir']); ax.plot([p['p'][0] + b*np.cos(d), p['p'][0] + 0.6*r*np.cos(d)], [p['p'][1] + b*np.sin(d), p['p'][1] + 0.6*r*np.sin(d)], 'c-', lw=6, alpha=.5)
for k in ('G', 'star'):
    if LAY.get(k): ax.add_patch(plt.Circle(LAY[k], 26 if k == 'G' else 14, color='g' if k == 'G' else 'y'))
cm = plt.get_cmap('viridis')
for j, N in enumerate(Ns):
    P = np.array([(t[0][j], t[1][j]) for t in o['tr']])[:max(1, int(o['fr'][j]) or len(o['tr']))]
    ax.plot(P[:, 0], P[:, 1], color=cm(j/max(1, len(Ns) - 1)), lw=1); ax.text(P[-1, 0], P[-1, 1], f'{N}:{int(o["res"][j])}', fontsize=7)
ax.add_patch(plt.Rectangle((0, 0), 1152, 648, fill=False)); plt.savefig(sys.argv[2], bbox_inches='tight')
