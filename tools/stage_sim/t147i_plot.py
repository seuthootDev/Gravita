# T147i 배치 그림: python t147i_plot.py <json> <번호> <out.png> — 본 맵 2 이긴 길(초록)·진 길(회색), 본 맵 1 블랙홀에 닿은 길(주황)
import sys, json, math, numpy as np, t147i_g as g
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Wedge
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]; fig, ax = plt.subplots(figsize=(13, 6.4)); X = g.samples(l, S, 3600)
def pl(mode, code, col, k, XX):
    q = g.go(l, XX, mode, trace=True); x = np.array([t[0] for t in q['tr']]); y = np.array([t[1] for t in q['tr']]); I = np.flatnonzero(q['res'] == code)
    for i in I[np.random.default_rng(0).permutation(len(I))[:k]]: e = int(q['fr'][i]); ax.plot(x[:e, i], y[:e, i], col, lw=.7, alpha=.7)
pl(2, 8, 'lightgray', 25, g.fl_(X)); a, n = [v.ravel() for v in np.meshgrid(np.arange(0, 121, 8), np.arange(4, 37, 4))]; pl(1, 17, 'orange', 25, g.fl_((X[0], a, n, a*0, a*0))); pl(2, 1, 'green', 30, g.fl_(X))
q, T = g.xy(l, S); ax.plot(T[:, 0], T[:, 1], 'b', lw=1.6); s = S; b = s[1]+s[2]; [ax.plot(T[i:j, 0], T[i:j, 1], 'r', lw=3) for i, j in ((s[1], b), (b+s[3], b+s[3]+s[4]))]
for p, c in zip(l['planets'], ('purple', 'red', 'magenta', 'teal')):
    r = g.R_(p); x, y = p['p']; ax.add_patch(Circle(p['p'], r, color=c, alpha=.6)); ax.add_patch(Circle(p['p'], g.F.M.PLANET[p['cls']][1], fill=False, ls=':', color='gray')); ax.text(x, y, p['ab'] + str(p['cls']), fontsize=7)
    if p['ab'] in ('giant', 'mag', 'sprite'): d = g.u(p.get('dir', p.get('tail', p.get('fan', 0)))); ax.arrow(x, y, *(d*170), color=c, width=2)
w = l['W']; d = np.array(w['size']); a = g.u(w['ang']); R = np.array([[a[0], -a[1]], [a[1], a[0]]]); c = (R@np.array([[-1, 1, 1, -1, -1], [-1, -1, 1, 1, -1]])*1.); pts = R@(np.array([[-1, 1, 1, -1, -1], [-1, -1, 1, 1, -1]])*d[:, None]/2) + np.array(w['p'])[:, None]; ax.plot(*pts, 'orangered'); ax.arrow(*w['p'], *(a*60), color='orangered', width=3)
ax.add_patch(Circle(l['O'], 40, color='orange')); ax.add_patch(Circle(l['G'], 35, color='lime')); C = l['cs']; t = math.tan(math.radians(C['tilt'])); ax.plot([C['x']-378*t, C['x']+378*t], [0, 756], 'c--')
ax.set_xlim(0, g.W); ax.set_ylim(g.H, 0); ax.set_aspect('equal'); plt.tight_layout(); plt.savefig(sys.argv[3], dpi=70); print(json.dumps(l), S, q['res'], q['fr'])
