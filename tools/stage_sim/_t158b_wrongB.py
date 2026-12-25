import sys, json, numpy as np
from t158b_opt import *
o, l, _ = json.load(open(sys.argv[1]))[int(sys.argv[2])]
pa = l['EA']['planets'][0]['p']; pw = l['EB']['worm'][0]['p']
EA = [l['EA'], dict(refl=[dict(p=pa, ang=0.785398, len=110.0)]), dict(wind=[dict(p=pa, size=(150, 90), ang=90.0)])]
C = []
for ang in (-1.571, -0.785398, 0.0, 0.785398, 1.571): C.append(('refl%.2f' % ang, dict(refl=[dict(p=pw, ang=ang, len=110.0)])))
for c in (0, 1, 2): C.append(('pl%d' % c, dict(planets=[dict(p=pw, cls=c)])))
for a in (0, 90, 180, 270): C.append(('wind%d' % a, dict(wind=[dict(p=pw, size=(150, 90), ang=float(a))])))
for n, e in C:
    r = [int(l3(l, elA=EA[a], elB=e)[0].sum()) for a in range(3)]
    print(n, r, flush=True)
