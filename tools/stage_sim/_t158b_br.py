import sys, json, numpy as np
from t158b_opt import *

o, l, _ = json.load(open(sys.argv[1]))[int(sys.argv[2])]
for m in (1, 2):
    q, up, dn = branch(pl(l), m); w = sweep(pl(l), m)['res'] == 17
    s = ''.join('W' if w[i] else ('u' if up[i] else ('d' if dn[i] else '.')) for i in range(len(LS)))
    print(m, s)
