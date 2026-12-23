# T152g 4th round: base/star got-check per star spot
import json, sys, numpy as np, t152g_g as f
o, l, S = json.load(open('t152g_c.json'))[0]
B = json.loads(sys.argv[1]); spots = json.loads(sys.argv[2])
for sp in spots:
    l2 = dict(l, star=tuple(sp))
    for dL in (-8,-4,0,4,8,12):
        x = [B[0]+dL] + B[1:]; q = f.go(l2, [[v] for v in x])
        print(sp, x, int(q['res'][0]), bool(q['got'][0]), round(float(q['used'][0]),2))
