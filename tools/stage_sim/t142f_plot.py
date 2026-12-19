# T142f 배치 그림: python t142f_plot.py <json> <idx> <out.png> [L A N ...] (A = 절대 프레임 시작, 여러 개 가능)
import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, t142f_g as g, t142f_ev as e, sim37
l = e.load(sys.argv[1], int(sys.argv[2])); out = sys.argv[3]; xs = [int(x) for x in sys.argv[4:]]
fig, ax = plt.subplots(figsize=(16, 7.56)); ax.set_xlim(0, 1600); ax.set_ylim(756, 0); ax.set_aspect('equal')
for p in l['planets']:
    b, R = sim37.PLANET[p['cls']][:2]; c = {'frb': 'teal' if p.get('strong') else 'c', 'ice': 'lightblue'}.get(p.get('ab'), 'b')
    ax.add_patch(plt.Circle(p['p'], b, color=c)); ax.add_patch(plt.Circle(p['p'], R, fill=False, ls=':', color=c))
    if p.get('ab') == 'ice': ax.add_patch(plt.Circle(p['p'], (b + 60)*1.3, fill=False, color='lightblue'))
for rl in l.get('rail', []):
    pts = np.array(rl['pts']); ax.plot(*pts.T, 'm-', lw=3); ax.add_patch(plt.Circle(pts[0], 38, fill=False, color='m'))
for t in l.get('turret', []):
    a = np.radians(t['aim']); ax.plot([t['p'][0], t['p'][0] + np.cos(a)*t['reach']], [t['p'][1], t['p'][1] + np.sin(a)*t['reach']], 'r--'); ax.plot(*t['p'], 'rs')
ax.plot(*l['ship'], 'k^'); ax.add_patch(plt.Circle(l['G'], 26, color='g'))
if l.get('star'): ax.plot(*l['star'], 'y*', ms=15)
for i in range(0, len(xs), 3):
    L, A, N = xs[i:i + 3]; q = sim37.run(l, [A], [A + N], L=L, maxf=L + 1400, trace=True)
    xy = np.array([[t[0][0], t[1][0]] for t in q['tr']]); ax.plot(*xy.T, '-', lw=1, label=f'L{L} A{A} N{N} res{int(q["res"][0])} fr{int(q["fr"][0])}')
    ax.plot(*xy[A - L], 'ko', ms=4) if 0 <= A - L < len(xy) else None
ax.legend(loc='lower right'); fig.savefig(out, dpi=60, bbox_inches='tight')
