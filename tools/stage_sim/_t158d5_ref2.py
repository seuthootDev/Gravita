import json, copy, numpy as np, t158d_g as g, t158d_g3 as g3
l = json.load(open('t158d_l3_53.json'))[0]; lo = copy.deepcopy(l); lo['turret'][1]['strong'] = False
G = g.grid2(l, sL=2); Go = g.grid2(lo, sL=2); print('L2 deploy inv', round(float((G ^ Go).sum() / G.sum()), 2))
kw = dict(sL=2, sA=5, sN=2); G = g3.grid3(l, 300, **kw); Go = g3.grid3(lo, 300, **kw); print('L3 deploy inv', round(float((G ^ Go).sum() / G.sum()), 2))
