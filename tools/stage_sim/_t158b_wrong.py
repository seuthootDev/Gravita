import sys, json, numpy as np
from t158b_opt import *
o, l, _ = json.load(open(sys.argv[1]))[int(sys.argv[2]) if len(sys.argv)>2 else 0]
pa = l['EA']['planets'][0]['p']; pw = l['EB']['worm'][0]['p']
EA = [l['EA'], dict(refl=[dict(p=pa, ang=0.785398, len=110.0)]), dict(wind=[dict(p=pa, size=(150, 90), ang=90.0)])]
EB = [l['EB'], dict(refl=[dict(p=pw, ang=-0.785398, len=110.0)]), dict(planets=[dict(p=pw, cls=0)])]
for a in range(3):
    for b in range(3):
        w = l3(l, elA=EA[a], elB=EB[b])[0]; w2 = (sweep(pl(l), 2, elA=EA[a])['res'] == 17).mean()
        print('a%d b%d' % (a, b), 'l3 wins', int(w.sum()), 'l2 win', round(float(w2), 3), '<- answer' if a == b == 0 else '')
