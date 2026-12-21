# T152b 배치 그림: python t152b_plot.py <in.json> <번호> <out.png> — 이긴 입력 40개(검정) + 기본 해법(파랑) + 밀기 구간(빨강)
import sys, json, numpy as np, t152b_g as g
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Circle
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]; X = g.samples(l, S, 6000, 9); w = g.res(l, X) == 1; V = g.wins(X, w)
F_ = plt.figure(figsize=(16, 7.6)); ax = F_.add_axes([.03, .04, .96, .95])
for p, c in zip(l['planets'], ('peru', 'tan')): ax.add_patch(Circle(p['p'], g.F.M.PLANET[p['cls']][0], color=c)); ax.add_patch(Circle(p['p'], g.F.M.PLANET[p['cls']][1], fill=False))
for t in l['turret']: e = np.array(t['p']) + t['reach']*g.u(t['aim']); ax.plot(*zip(t['p'], e), 'm-' if t.get('strong') else 'b-', lw=2); ax.plot(*t['p'], 'ks', ms=10)
r = l['refl'][0]; d = np.array([np.cos(r['ang']), np.sin(r['ang'])])*r['len']/2; ax.plot(*zip(np.array(r['p']) - d, np.array(r['p']) + d), 'c-', lw=5)
e = l['geo'][0]; ax.add_patch(Circle(e['p'], e['r'], color='r', alpha=.25)); ax.add_patch(Circle(l['G'], 26, fill=False, color='lime', lw=4))
for a in g.full(l)['ast'][:1]: ax.plot([a['p'][0], a['p'][0] + 18*a['v'][0]], [a['p'][1], a['p'][1] + 18*a['v'][1]], 'k--')
for v in V[np.random.default_rng(0).permutation(len(V))[:40]].tolist(): T_ = g.xy(l, v)[1]; ax.plot(T_[:, 0], T_[:, 1], 'k-', lw=.4)
T_ = g.xy(l, S)[1]; ax.plot(T_[:, 0], T_[:, 1], 'b-', lw=2); b = S[1] + S[2]; a2 = b + S[3]
for s_, e_ in ((S[1], b), (a2, a2 + S[4])): ax.plot(T_[s_:e_, 0], T_[s_:e_, 1], 'r-', lw=4)
ax.set_xlim(0, g.W); ax.set_ylim(g.H, 0); ax.set_title(str(o.get('Lw')) + ' ' + str(S)); plt.savefig(sys.argv[3], dpi=60)
