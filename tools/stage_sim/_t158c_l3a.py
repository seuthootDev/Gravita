import json, collections, numpy as np, t158c_g as g
l = json.load(open('t158c_l12_r2_fix0.json'))[0]; L = np.arange(0, 3600, 4)
q = g.go(l, [L, 0, 0], 3, 900, trace=True); print('idle3', collections.Counter(q['res'].tolist()).most_common(6))
print('fr pct', np.percentile(q['fr'][q['res'] > 0], [10, 50, 90]))
D = g.dens_(q); idx = np.argwhere(D > .1); print('cells >.1', len(idx))
for a, b in sorted(idx.tolist(), key=lambda z: -D[z[0], z[1]])[:15]: print((a*40+20, b*40+20), round(float(D[a, b]), 2))
print('planets', [(p['p'], p['cls'], p.get('ab')) for p in l['planets']], 'turret', [(t['kind'], t['p'], t['aim'], t['reach']) for t in l['turret']], 'ship', l['ship'], 'v0', l['v0'])
