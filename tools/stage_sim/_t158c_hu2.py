import json, sys, math, numpy as np, collections, t158c_g as g
l = json.load(open(sys.argv[1]))[0]; l = dict(l, fu=[l['fu'][0]]*2 + [l['fu'][2]]); r = np.random.default_rng(1); n = 1500; t = g.tk(l, 2)
X = [r.integers(0, 3600, n), r.integers(0, 211, n), r.integers(3, t + 1, n)]; q0 = g.go(l, X, 2, 700, elA=None, trace=True)
print('noHU', collections.Counter(q0['res'].tolist())); pm = l['planets'][g.PM]['p']; tr = q0['tr']
dm = []
for i in range(n):
    e = len(tr) if q0['res'][i] == 0 else int(q0['fr'][i]); 
    if e > 40: dm.append(min(math.hypot(tr[f][0][i]-pm[0], tr[f][1][i]-pm[1]) for f in range(0, e, 2)))
print('min dist to M pct', np.percentile(dm, [5, 25, 50, 75]).round(), 'n', len(dm), 'M', pm, 'MG', l['planets'][1]['p'], 'HA', l['HA'], 'ship', l['ship'])
for Ro in (130, 170, 210, 250):
  for P in (300, 600):
    hu = dict(p=pm, r=50., strong=True, spin=1, orbit=(pm[0], pm[1], Ro, 2*math.pi*60/P, 0.))
    q = g.go(dict(l, HU=hu), X, 2, 700, trace=False)
    ch = (q['res'] != q0['res']) | (np.abs(q['fr'] - q0['fr']) > 3)
    print(Ro, P, 'changed', round(ch.mean(), 3), collections.Counter(q['res'][ch].tolist()).most_common(4))
