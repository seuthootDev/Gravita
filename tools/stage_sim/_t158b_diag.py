import sys, json, numpy as np
from t158b_gen import *
P = json.load(open(sys.argv[1]))
for l in P[:8]:
    q1, up, dn = branch(pl(l), 1); kg = l['_i']['kg']; codes = {}
    for c in q1['res'].tolist(): codes[c] = codes.get(c, 0) + 1
    fr = q1['fr']; print('up', int(up.sum()), 'dn', int(dn.sum()), 'alive60', int(alive_to(q1, kg+60).sum()), 'kg', kg, 'codes', codes, 'medfr', int(np.median(fr)), 'G', l['G'])
