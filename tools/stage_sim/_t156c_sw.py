import json, numpy as np, t156c_g as G
o, l, S = json.load(open('t156c_c.json'))[0]
for m in (500, 3000):
    X = G.X_(l, m=m); q = G.go(dict(l, star=(468.0, 236.0)), G.g.fl_(X)); w = q['res'] == 1; print(m, 'star/win', round(float((q['got'] & w).sum()/w.sum()), 3))
