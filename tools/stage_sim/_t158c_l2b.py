import json, sys, numpy as np, t158c_g as g
C = json.load(open(sys.argv[1])); r = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 0); out = []
for l in C:
    l = dict(l, fu=[l['fu'][0], l['fu'][0], l['fu'][2]])
    res = g.st_hu2(r, l)
    if res: l2, w2 = res; print('L2 ok w2', round(w2, 3), 'HU', l2['HU'], 'HB', l2['HB']); out.append(dict(l2, _i=dict(l['_i'], w2=round(w2, 3))))
print('FAIL', g.FAIL); json.dump(out, open(sys.argv[1].replace('_l1_', '_l2b_'), 'w'), indent=0)
