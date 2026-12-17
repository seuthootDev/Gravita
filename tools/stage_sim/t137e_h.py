# T137e 손 배치 샌드박스: python t137e_h.py out.png  (lay()를 고쳐 가며 궤적을 본다)
import sys, json, numpy as np, sim34
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
W_, H_ = 1728, 756
def lay():
    l = dict(ship=(90.0, 120.0), v0=(340.0, 0.0), wb=(0, 0, W_, H_), fuel=0.5, margin=160.0, vmax=600.0, planets=[], refl=[], turret=[], GR=60.0,
             sun=[dict(p=(430.0, 330.0), period=0, on=3.0, phase=0.0)], G=(1500.0, 600.0))
    return l
def trace(l, L, A, N, maxf=1500):
    q = sim34.run(l, [L + A], [L + A + N], L=L, maxf=L + maxf, trace=True)
    xy = np.array([[t[0][0], t[1][0]] for t in q['tr']]); return q, xy
def draw(l, runs, out):
    fig, ax = plt.subplots(figsize=(17.28, 7.56)); ax.set_xlim(0, W_); ax.set_ylim(H_, 0); ax.set_aspect('equal'); ax.grid(True)
    for s in l['sun']: ax.add_patch(plt.Circle(s['p'], 80, color='orange')); ax.add_patch(plt.Circle(s['p'], 150, fill=False, color='orange', ls='--')); ax.add_patch(plt.Circle(s['p'], 340, fill=False, color='orange', ls=':'))
    for p in l['planets']:
        c = {'fire': 'r', 'ice': 'c', 'magnetar': 'm'}.get(p.get('ab'), 'g'); ax.add_patch(plt.Circle(p['p'], 18 + 10*p['cls'], color=c))
    for r in l['refl']:
        d = np.array([np.cos(r['ang']), np.sin(r['ang'])])*r['len']/2; ax.plot(*np.array([r['p'] - d, r['p'] + d]).T, lw=4, color='gold')
    for t in l['turret']: ax.plot(*t['p'], 's', ms=10, color='lime')
    ax.plot(*l['G'], '*', ms=20, color='gold')
    for (L, A, N), col in runs:
        q, xy = trace(l, L, A, N); ax.plot(xy[:, 0], xy[:, 1], lw=1.2, color=col)
        k = min(A, len(xy) - 1); k2 = min(A + N, len(xy) - 1); ax.plot(xy[k:k2, 0], xy[k:k2, 1], lw=3, color=col)
        print((L, A, N), 'res', int(q['res'][0]), 'fr', int(q['fr'][0]), 'steam', int(q['steam_f'][0]), 'cap', int(q['cap_n'][0]), 'bo', int(q['bounces'][0]), 'used', round(float(q['used'][0]), 2))
    fig.savefig(out, dpi=50, bbox_inches='tight')
if __name__ == '__main__':
    l = lay(); runs = [((0, 0, 0), 'k')] + [((0, a, n), c) for a, n, c in [(60, 20, 'b'), (60, 40, 'g'), (100, 30, 'r'), (140, 30, 'purple')]]
    draw(l, runs, sys.argv[1])
