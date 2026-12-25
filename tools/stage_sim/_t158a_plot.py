import json, sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, t158a_g as g, sim42 as S42
l = json.load(open('_t158a_dump.json')); d = json.load(open('_t158a_dump2.json')); k0 = d['k0']; r = np.random.default_rng(0)
fig, ax = plt.subplots(figsize=(10.24, 5.76)); ax.set_xlim(0, 1024); ax.set_ylim(576, 0)
for m, col in ((2, 'b'), (1, 'g')):
    X = g.pens(r, l, m, 150, a0=max(0, k0-15) if m == 2 else 0, a1=k0+45 if m == 2 else 60); q = g.go(dict(l, cs=None), X, m, trace=True); tr = q['tr']
    for i in range(0, 150, 2):
        n = len(tr) if q['res'][i] == 0 else min(len(tr), q['fr'][i]); ax.plot([tr[f][0][i] for f in range(n)], [tr[f][1][i] for f in range(n)], col, lw=.3, alpha=.5)
    q = g.go(dict(l, cs=None), [np.arange(0, 240, 8), 0, 0], m, trace=True); tr = q['tr']
    for i in range(len(q['res'])):
        n = len(tr) if q['res'][i] == 0 else min(len(tr), q['fr'][i]); ax.plot([tr[f][0][i] for f in range(n)], [tr[f][1][i] for f in range(n)], 'r', lw=.4)
for p in l['planets']: ax.add_patch(plt.Circle(p['p'], S42.PLANET[p['cls']][0], color='orange' if p.get('ab') == 'fire' else 'gray'))
for p in l['pulsar']: ax.plot(*p['p'], 'm*', ms=12)
for gg in l['geo']: ax.add_patch(plt.Circle(gg['p'], gg['r'], fill=False, color='c'))
ax.plot(*l['WA'][0], 'ko', ms=8); ax.plot(*l['WA'][1], 'ks', ms=8); ax.plot(*l['HA'], 'X', color='orange', ms=12); ax.plot(*l['ship'], 'g>', ms=10)
plt.savefig('../../_tmp/t158a_dbg.png', dpi=60, bbox_inches='tight')
