import sys, json, numpy as np
from sim9m import run, moon_xy
from t39bm import measure
from t39s2 import runs
from t123 import moon_deg
lay = json.loads(sys.argv[1]); st = 2
m = measure(lay, 0, 900, st); off = measure(lay, 0, 900, st, moon_on=[False])
for ab in (0, 30, 45, 60):
    ok = m['hold'] & (m['aband'] >= ab) & ~m['idle'] & ~off['anyw']; ok[m['Ls'] < 30] = False
    w, bs = runs(ok, 0)
    if w: print('aband>=', ab, 'win', w*st, m['Ls'][bs[0]], m['Ls'][bs[1]], 'moon', moon_deg(lay, m['Ls'][bs[0]]), moon_deg(lay, m['Ls'][bs[1]]))
ok = m['hold'] & (m['aband'] >= 30) & ~m['idle'] & ~off['anyw']; ok[m['Ls'] < 30] = False; w, bs = runs(ok, 0)
sel = slice(bs[0], bs[1]+1)
print('aband min/med', m['aband'][sel].min(), int(np.median(m['aband'][sel])), 'nband min/med', m['nband'][sel].min(), int(np.median(m['nband'][sel])), 'ff', m['ff'])
print('first anyW L', m['Ls'][m['anyw']][:1], 'anyW L<30', m['anyw'][m['Ls'] < 30].any(), 'moon-off anyW', int(off['anyw'].sum()), 'idle wins', int(m['idle'].sum()))
print('anyw segments', [(int(m['Ls'][a]), int(m['Ls'][b])) for a, b in __import__('t39h').segs(range(len(m['Ls'])), m['anyw'])] if False else '')
L = int(m['Ls'][(bs[0]+bs[1])//2]); r = run(lay, [L], [L], [L+10**6], trace=True, maxf=L+900)
print('mid L', L, 'res', r['res'], r['fr'], 'used', r['used'])
tr = r["tr"]; pts = [(int(x[0]), int(y[0])) for i, (x, y) in enumerate(tr) if i % 30 == 0]
print(pts)
