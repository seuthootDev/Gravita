# T96 길 그림: env T96 배치, argv = 출력 png, 선택 'A2 N2'(둘째 추진, 모든 N1에 같게)
import os, sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sim21
from sim21 import run, rail_poly
from sim9 import PLANET
lay = json.loads(os.environ['T96']); NF = int(round(lay['fuel']*60))
A2 = int(sys.argv[2]) if len(sys.argv) > 2 else 0; N2 = int(sys.argv[3]) if len(sys.argv) > 3 else 0
N1 = np.arange(0, NF + 1, max(1, NF//12)); sim21.SGR_STEP = 1e-6
o = run(lay, np.zeros(len(N1), int), N1, L=0, A2=np.full(len(N1), A2), B2=np.full(len(N1), A2 + N2), maxf=900, trace=True)
fig, ax = plt.subplots(figsize=(10, 6)); wb = lay.get('wb', [0, 0, 1600, 900])
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
for i, n in enumerate(N1):
    e = o['fr'][i] if o['fr'][i] else len(X); ax.plot(X[:e, i], Y[:e, i], lw=0.8, label=f'{n}:{o["res"][i]}')
for p in lay['planets']:
    b, r, *_ = PLANET[p['cls']]; ax.add_patch(plt.Circle(p['p'], b, color='k')); ax.add_patch(plt.Circle(p['p'], r, fill=False, ls=':'))
    if p.get('ab') == 'magnetar': ax.add_patch(plt.Circle(p['p'], b + 60, fill=False, color='m'))
for c in lay.get('charger', []): ax.add_patch(plt.Circle(c, 38, color='g', alpha=0.4))
for rl in lay.get('rail', []): q = np.array(rail_poly(rl['pts'])[0]); ax.plot(q[:, 0], q[:, 1], 'c', lw=3, alpha=0.5)
ax.add_patch(plt.Circle(lay['G'], lay.get('GR', 44), color='orange', alpha=0.4))
if lay.get('star'): ax.plot(*lay['star'], 'y*', ms=12)
ax.set_xlim(wb[0], wb[0] + wb[2]); ax.set_ylim(wb[1] + wb[3], wb[1]); ax.set_aspect('equal'); ax.legend(fontsize=6, ncol=2); fig.savefig(sys.argv[1], dpi=60)
