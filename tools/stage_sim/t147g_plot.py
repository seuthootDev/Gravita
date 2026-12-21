# T147g 배치 그림: python t147g_plot.py <in.json> <칸수> <out.png> [i0]
import sys, json, numpy as np, t147g_g as g, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
pool = json.load(open(sys.argv[1])); n = int(sys.argv[2]); i0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0; fig, ax = plt.subplots(n, 1, figsize=(11, 5.1*n)); ax = np.atleast_1d(ax)
for a, (o, l, S) in zip(ax, pool[i0:i0+n]):
    a.set_xlim(0, g.W); a.set_ylim(g.H, 0); a.set_aspect('equal'); a.set_facecolor('#0b1020'); C = ['#ff66cc', '#cc0066', '#55aaff', '#999999']; add = lambda c, r, **k: a.add_patch(plt.Circle(c, r, **k))
    for i, q in enumerate(l['planets']):
        R = g.F.M.PLANET[q['cls']]; add(q['p'], R[0], color=C[i]); add(q['p'], R[1], fill=False, ec=C[i], lw=.5, ls=':')
        if 'ab' in q: add(q['p'], g.ZN(q), fill=False, ec=C[i])
        if q.get('strong'): add(q['p'], R[1]*1.6, fill=False, ec='w', ls='--', lw=.6)
    w = l['wind'][0]; c = np.array(w['p']); x, y = g.u(w['ang']), g.u(w['ang']+90); P = np.array([c+i*x*w['size'][0]/2+j*y*w['size'][1]/2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]); a.plot(*P.T, c='orange'); a.arrow(*(c-x*40), *(x*80), color='orange', width=3)
    t = l['turret'][0]; e = np.array(t['p'])+g.u(t['aim'])*t['reach']; a.plot([t['p'][0], e[0]], [t['p'][1], e[1]], c='yellow', lw=1); add(t['p'], 18, color='yellow'); R = g.F.M.rail_poly(l['rail'][0]['pts'])[0]; a.plot(*R.T, c='#8888ff', lw=5, alpha=.5); add(l['G'], 26, color='lime'); add(l['ship'], 10, color='w')
    X = g.samples(l, S, 14400); V = g.wins(X, g.res(l, X) == 1)
    for v in V[np.random.default_rng(0).permutation(len(V))[:25]]: q, T = g.xy(l, v.tolist()); a.plot(T[:, 0], T[:, 1], c='c', lw=.4)
    q, T = g.xy(l, S); a.plot(T[:, 0], T[:, 1], c='w', lw=1.4); A = g.absS(l, S)
    for s0, n0 in ((S[1], S[2]), (A[5], S[6])): a.plot(T[s0:s0+n0, 0], T[s0:s0+n0, 1], c='r', lw=3)
    a.set_title(f"S={S} res={q['res'][0]} fr={q['fr'][0]} used={q['used'][0]:.2f} fuel={l['fuel']} vmax={l['vmax']} band={o.get('band')}", fontsize=8)
plt.tight_layout(); plt.savefig(sys.argv[3], dpi=62)
