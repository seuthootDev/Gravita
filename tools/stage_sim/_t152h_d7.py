import json, numpy as np, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; SR = float(F.M.STAR_R)
S1, S0 = [1956, 6, 18, 66, 40], [1956, 5, 18, 60, 40]
z = F.run(l, *[[S1[i], S0[i]] for i in range(5)], maxf=1000, trace=True)
for e in range(2): print('fr', z['fr'][e])
P = [np.array([[t[0][e], t[1][e]] for t in z['tr']])[:z['fr'][e]] for e in range(2)]
for p in [(1056, 238), (1064, 230), (1016, 270), (1024, 262), (1072, 222), (1080, 214), (1136, 166), (1144, 158), (1040, 250), (1048, 244)]:
    d = [float(np.min(np.hypot(*(Q - p).T))) for Q in P]; print(p, 'star d', round(d[0], 1), 'base d', round(d[1], 1), 'SR', SR, 'margins', round(SR - d[0], 1), round(d[1] - SR, 1))
import t152c_g as g
C = []
for x in range(990, 1110, 3):
    for y in range(190, 300, 3):
        d = [float(np.min(np.hypot(*(Q - (x, y)).T))) for Q in P]; C.append((min(SR - d[0], d[1] - SR), (x, y)))
C.sort(reverse=True); print(C[:5])
for m, p in C[:4]:
    l2 = dict(l, star=p); print(p, round(m, 1), g.bands(l2, S1, got=True), g.bands(l2, S0), F.run(l2, *[[S1[i], S0[i]] for i in range(5)], maxf=1000)['got'])
