import json, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
o, l, S = json.load(open('t152h_b7.json'))[0]; SR = float(F.M.STAR_R)
S1, S0 = [1956, 6, 18, 66, 40], [1956, 5, 18, 60, 40]
z = F.run(l, *[[S1[i], S0[i]] for i in range(5)], maxf=1000, trace=True)
P = [np.array([[t[0][e], t[1][e]] for t in z['tr']])[:z['fr'][e]] for e in range(2)]; out = []
for x in range(960, 1160, 4):
    for y in range(150, 320, 4):
        d = [float(np.min(np.hypot(*(Q - (x, y)).T))) for Q in P]
        if d[0] > SR - 4 or d[1] < SR + 3: continue
        l2 = dict(l, star=(x, y)); a = min(g.bands(l2, S1, got=True)); b = min(g.bands(l2, S0))
        out.append((min(a, b), round(d[1] - SR, 1), round(SR - d[0], 1), (x, y)))
out.sort(reverse=True); print(len(out)); [print(r) for r in out[:12]]
