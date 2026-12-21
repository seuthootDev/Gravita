# T147j 배치 그림(확인용): python t147j_plot.py place|full <번호> → ../../_tmp/t147j_*.png
import sys, json, math, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, t147j_g as g, t147j_lay as LY, t147j_fin as f
def bg(ax, l, F=None):
    for q in l['planets']:
        ax.add_patch(plt.Circle(q['p'], g.R_(q), color={'tgf': 'gray', 'giant': 'purple', 'sprite': 'red', 'mag': 'teal', 'magnetar': 'navy'}[q['ab']])); z = {'mag': 90, 'tgf': 135, 'sprite': 90, 'magnetar': 90}.get(q['ab']); z and ax.add_patch(plt.Circle(q['p'], g.R_(q) + z, fill=False, ls=':'))
        if q['ab'] in ('mag', 'giant'): d = g.u(q.get('tail', q.get('dir'))); ax.plot([q['p'][0], q['p'][0] + 260*d[0]], [q['p'][1], q['p'][1] + 260*d[1]], 'c' if q['ab'] == 'mag' else 'm', lw=1)
    ax.set_xlim(0, 2160); ax.set_ylim(756, 0); ax.set_aspect('equal')
if __name__ == '__main__':
    if sys.argv[1] == 'place':
        D = json.load(open('t147j_place.json'))[:6]; fig, A = plt.subplots(2, 3, figsize=(18, 7))
        for ax, F in zip(A.flat, D):
            bg(ax, dict(planets=F['pl'])); b = dict(v=F['v'], h0=F['h0'], pl=F['pl']); o = np.array(F['rail'][2]); pl = [dict(q, p=tuple(np.array(q['p']) - o)) for q in F['pl']]; T = f.path(dict(b, pl=pl), F['n'] + 5, E=tuple(np.array(F['U2']) - o))[2][:, :2] + o; ax.plot(*T.T, 'k'); ax.set_xlim(1340, 2160)
            for k in ('A1', 'U2', 'A2', 'G', 'B2'): ax.text(*F[k], k, color='b')
            ax.set_title(f"{F['src'][1]} turn {F['turn']} n {F['n']} v {F['v']} h0 {F['h0']}")
        fig.savefig('../../_tmp/t147j_place.png', dpi=55, bbox_inches='tight')
    else:
        l = LY.base(); S = LY.load()[1]; fig, ax = plt.subplots(figsize=(18, 7)); bg(ax, l); o = LY.run(l, [[s] for s in S], 2200, trace=True); T = np.array([(a[0][0], a[1][0]) for a in o['tr']]); ax.plot(*T.T, 'k.', ms=1.5)
        for i, w in enumerate(l['worm']): ax.text(*w['p'], ['w1', 'w2', 'U1', 'A1', 'B1', 'U2', 'A2', 'B2'][i], color='b')
        ax.text(*l['G'], 'GOAL', color='g'); ax.text(*l['ship'], 'SHIP'); ax.set_title(f"{S} res {o['res']} {o['fr']}"); fig.savefig('../../_tmp/t147j_full.png', dpi=60, bbox_inches='tight')
