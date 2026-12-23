import json, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; l = dict(l, star=(1036, 252))
for s in ([13, 18, 52, 40], [6, 18, 66, 40]):
    L = np.arange(0, 1400); q = F.run(l, L, s[0], s[1], s[2], s[3], maxf=1000); w = L[q['res'] == 1]; print(s, w.tolist()[:80])
