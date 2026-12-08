# T50 궤적 그림: plot(lay, plans, out) — plans = [(A1, B1, A2, B2, 색, 이름)], 천체·영향권·서리·반사판·Goal·별·맵 테두리.
import numpy as np, sim12 as S
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt


def plot(lay, plans, out, maxf=1800, **kw):
    wb = lay['wb']; fig, ax = plt.subplots(figsize=(14, 14*wb[3]/wb[2]+0.6)); ax.set_facecolor('#101020')
    ax.add_patch(plt.Rectangle((0, 0), wb[2], wb[3], fill=False, ec='w', lw=0.5))
    for p in lay['planets']:
        b, R = S.PLANET[p['cls']][:2]
        ax.add_patch(plt.Circle(p['p'], R, fill=False, ec='#6080ff', ls='--', lw=0.6))
        ax.add_patch(plt.Circle(p['p'], b, color={'ice': '#bdf', 'fire': '#f84', 'mag': '#86f'}.get(p.get('ab'), '#a97')))
        if p.get('ab') == 'ice': ax.add_patch(plt.Circle(p['p'], b+S.FROST_MARGIN, fill=False, ec='#9ef', lw=1))
        if p.get('ab') == 'mag': ax.add_patch(plt.Circle(p['p'], b+S.MAG_MARGIN, fill=False, ec='#c9f', lw=1))
    for r in lay.get('refl', []):
        ux = np.cos(r['ang'])*r['len']/2; uy = np.sin(r['ang'])*r['len']/2
        ax.plot([r['p'][0]-ux, r['p'][0]+ux], [r['p'][1]-uy, r['p'][1]+uy], color='#ddd', lw=3)
    for c in lay.get('charger', []): ax.add_patch(plt.Circle(c, 20, color='#fa0'))
    if lay.get('G'): ax.add_patch(plt.Circle(lay['G'], 26, color='#3f8'))
    if lay.get('star'): ax.plot(*lay['star'], marker='*', color='y', ms=14)
    ax.plot(*lay['ship'], marker='o', color='w')
    for (a, b, a2, b2, col, nm) in plans:
        o = S.run(lay, [a], [b], A2=np.array([a2]), B2=np.array([b2]), maxf=maxf, trace=True, **kw)
        X = np.array([t[0][0] for t in o['tr']]); Y = np.array([t[1][0] for t in o['tr']])
        e = o['fr'][0] if o['fr'][0] > 0 else len(X)
        f = np.arange(e); th = ((f >= a) & (f < b)) | ((f >= a2) & (f < b2))
        ax.plot(X[:e], Y[:e], color=col, lw=1, label='%s r%d f%d u%.2f' % (nm, o['res'][0], o['fr'][0], o['used'][0]))
        ax.scatter(X[:e][th], Y[:e][th], color=col, s=4)
    ax.set_xlim(-60, wb[2]+60); ax.set_ylim(wb[3]+60, -60); ax.set_aspect('equal'); ax.legend(fontsize=7, loc='lower right')
    fig.tight_layout(); fig.savefig(out, dpi=70); plt.close(fig)
