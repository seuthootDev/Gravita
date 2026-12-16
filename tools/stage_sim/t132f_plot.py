# T132f 그림: 배치 + 궤적 몇 개 → png
import sys, json, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sim33
from sim9 import PLANET
def draw(lay, runs, out, title=''):
    fig, ax = plt.subplots(figsize=(16, 7.56)); ax.set_xlim(0, lay['wb'][2]); ax.set_ylim(lay['wb'][3], 0); ax.set_aspect('equal')
    for i, p in enumerate(lay['planets']):
        b, rr = PLANET[p['cls']][:2]; c = {'mag': 'purple', 'tgf': 'orange'}.get(p.get('ab'), 'gray')
        ax.add_patch(plt.Circle(p['p'], b, color=c)); ax.add_patch(plt.Circle(p['p'], rr, fill=False, ls=':', color=c))
        if p.get('ab') == 'mag': ax.add_patch(plt.Circle(p['p'], b+90, fill=False, color=c))
        if p.get('ab') == 'tgf': ax.add_patch(plt.Circle(p['p'], b+90, fill=False, color=c, ls='--'))
    for t in lay['turret']:
        a = np.radians(t['aim']); c = {'laser': 'red', 'freeze': 'cyan', 'gun': 'green'}[t['kind']]
        ax.plot([t['p'][0], t['p'][0]+np.cos(a)*t['reach']], [t['p'][1], t['p'][1]+np.sin(a)*t['reach']], color=c, lw=2); ax.plot(*t['p'], 's', color=c)
    if lay.get('G'): ax.add_patch(plt.Circle(lay['G'], 44, color='lime', alpha=.5))
    if lay.get('star'): ax.plot(*lay['star'], '*', color='gold', ms=15)
    for (L, A, B, A2, B2), col in runs:
        q = sim33.run(lay, [A], [B], A2=[A2], B2=[B2], L=L, maxf=L+1300, trace=True)
        xy = np.array([[t[0][0], t[1][0]] for t in q['tr']]); ax.plot(xy[:, 0], xy[:, 1], color=col, lw=1)
        th = [i for i in range(len(xy)) if A <= L+i < B or A2 <= L+i < B2]; ax.plot(xy[th, 0], xy[th, 1], '.', color=col, ms=3)
        print('run', L, A, B, A2, B2, 'res', q['res'][0], 'fr', q['fr'][0], 'frz', q['frz_n'][0], 'used', round(float(q['used'][0]), 2))
    ax.set_title(title); fig.savefig(out, dpi=60, bbox_inches='tight')
if __name__ == '__main__':
    d = json.load(open(sys.argv[1])); lay = d[int(sys.argv[2])][1]
    lay.setdefault('G', None)
    runs = [((L, L+1, L+1, L+2, L+2), 'w') for L in range(0, 240, 30)]
    lay2 = dict(lay); lay2['planets'] = lay['planets']
    draw(lay2, [((L, L+1, L+1, L+2, L+2), c) for L, c in zip(range(0, 240, 40), 'brgcmk')], '../../_tmp/t132f_plot.png')
