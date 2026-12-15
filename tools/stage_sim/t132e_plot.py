# T132e 궤적 그림: python t132e_plot.py out.png "L,A,B[,A2,B2]" ...  (A/B 없음 = -1)
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import sim33 as S, t132e_lay as T
RES = {0: '...', 1: 'WIN', 2: 'PLAN', 3: 'MOON', 4: 'OUT', 5: 'BH', 6: 'HAZ', 8: 'HEAT', 14: 'SGR', 15: 'LAS'}
def draw(ax, lay):
    for p in lay['planets']:
        b, r = S.PLANET[p['cls']][0]*S.HB, S.PLANET[p['cls']][1]
        c = {'magnetar': 'm', 'fire': 'r', 'blue': 'c'}.get(p.get('ab'), 'gray')
        ax.add_patch(plt.Circle(p['p'], b, color=c, alpha=.6)); ax.add_patch(plt.Circle(p['p'], r, fill=False, ls=':', color=c))
        if p.get('ab') == 'magnetar': ax.add_patch(plt.Circle(p['p'], b/S.HB + S.MGR_MARGIN, fill=False, color='m'))
        if p.get('ab') == 'fire': ax.add_patch(plt.Circle(p['p'], b/S.HB + S.HEAT_MARGIN, fill=False, color='r'))
        if p.get('ab') == 'blue':
            a = np.radians(p.get('dir', 0)); L_ = r*S.BLUE_REACH
            ax.plot([p['p'][0], p['p'][0] + np.cos(a)*L_], [p['p'][1], p['p'][1] + np.sin(a)*L_], 'c-', lw=6, alpha=.4)
    for r in lay.get('refl', []):
        a = r['ang']; h = r['len']/2; c = np.array(r['p'])
        ax.plot([c[0]-np.cos(a)*h, c[0]+np.cos(a)*h], [c[1]-np.sin(a)*h, c[1]+np.sin(a)*h], 'y-', lw=3)
    for c in lay.get('charger', []): ax.add_patch(plt.Circle(c, 20, color='lime'))
    if lay.get('fin'): ax.add_patch(plt.Circle(lay['fin']['p'], lay['fin']['r'], fill=False, color='orange', lw=2))
    if lay.get('G'): ax.add_patch(plt.Circle(lay['G'], 26, color='gold'))
    if lay.get('star'): ax.plot(*lay['star'], 'y*', ms=14)
def main():
    import os, json; out = sys.argv[1]; lay = T.lay(json.loads(os.environ.get('P','{}')))
    fig, ax = plt.subplots(figsize=(13, 5.7)); draw(ax, lay)
    for k, s in enumerate(sys.argv[2:]):
        v = [int(x) for x in s.split(',')]
        L = v[0]; A = v[1] if len(v) > 1 else -1; B = v[2] if len(v) > 2 else -1
        A2 = [v[3]] if len(v) > 3 else None; B2 = [v[4]] if len(v) > 4 else None
        r = S.run(lay, [A], [B], L=L, A2=A2, B2=B2, maxf=2400, trace=True)
        xs = [t[0][0] for t in r['tr']]; ys = [t[1][0] for t in r['tr']]
        ax.plot(xs, ys, '-', lw=1, label=f"{s} {RES.get(int(r['res'][0]), r['res'][0])} f{r['fr'][0]} fuel{r['fuel'][0]:.2f} h{r['peak_heat'][0]:.2f} ch{r['charge_f'][0]}")
    ax.set_xlim(0, 1728); ax.set_ylim(756, 0); ax.set_aspect('equal'); ax.legend(fontsize=6, loc='lower left')
    fig.tight_layout(); fig.savefig(out, dpi=70)
main()
