# T147h 배치 그림: python t147h_plot.py <in.json> <칸수> <out.png>
import sys, json, numpy as np, t147h_g as g, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def draw(a, l, S, nm='', extra=()):
    a.set_xlim(0, g.W); a.set_ylim(g.H, 0); a.set_aspect('equal'); a.set_facecolor('#0b1020'); C = ['#66aaff', '#00ccaa', '#ffdd55', '#999999']; add = lambda c, r, **k: a.add_patch(plt.Circle(c, r, **k))
    for i, q in enumerate(l['planets']):
        R = g.F.M.PLANET[q['cls']]; add(q['p'], R[0], color=C[i]); add(q['p'], R[1], fill=False, ec=C[i], lw=.5, ls=':')
        if q.get('ab') == 'mag': add(q['p'], R[0]+90, fill=False, ec=C[i])
    for c, R in g.tailc(l['planets'][1]): add(c, R, fill=False, ec=C[1], lw=.5)
    q = l['planets'][0]; p = np.array(q['p']); R = g.F.M.PLANET[q['cls']]; e = p + g.u(q['dir'])*R[1]*.6; a.plot([p[0], e[0]], [p[1], e[1]], c=C[0], lw=8, alpha=.5)
    s = l['sun'][0]['p']; add(s, 112, color='#3355ff'); add(s, 140, fill=False, ec='w'); add(s, 210, fill=False, ec='w', ls='--')
    t = l['turret'][0]; e = np.array(t['p'])+g.u(t['aim'])*t['reach']; a.plot([t['p'][0], e[0]], [t['p'][1], e[1]], c='yellow', lw=1); add(t['p'], 18, color='yellow'); add(l['G'], 26, color='lime'); add(l['ship'], 10, color='w')
    if l.get('star'): add(l['star'], 12, color='gold')
    X = g.samples(l, S, 10800); V = g.wins(X, g.res(l, X) == 1)
    for v in V[np.random.default_rng(0).permutation(len(V))[:25]]: T = g.xy(l, v.tolist())[1]; a.plot(T[:, 0], T[:, 1], c='c', lw=.4)
    for S_, c in ((S, 'w'),) + tuple(extra):
        q, T = g.xy(l, S_); a.plot(T[:, 0], T[:, 1], c=c, lw=1.4); b = S_[1] + S_[2]
        for x, n in ((S_[1], S_[2]), (b + S_[3], S_[4])): a.plot(T[x:x+n, 0], T[x:x+n, 1], c='r', lw=3)
    q, T = g.xy(l, S); a.set_title(f"{nm} S={S} res={q['res'][0]} fr={q['fr'][0]} used={q['used'][0]:.2f} fuel={l['fuel']} vmax={l['vmax']}", fontsize=8)
if __name__ == '__main__':
    pool = json.load(open(sys.argv[1])); n = int(sys.argv[2]); fig, ax = plt.subplots(n, 1, figsize=(11, 5.1*n)); ax = np.atleast_1d(ax)
    for a, (o, l, S) in zip(ax, pool): draw(a, l, S)
    plt.tight_layout(); plt.savefig(sys.argv[3], dpi=62)
