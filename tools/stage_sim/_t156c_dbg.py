import json, math, numpy as np, t156c_g as G, t152c_g as g
o, l, S = json.load(open('t156c_c.json'))[0]; R = G.F.M.STAR_R
q, TB = G.xy(l, [200, 20, 33, 178, 7]); TB = TB[:int(q['fr'][0])]
sv = [192, 36, 34, 168, 36]; qv, T = G.xy(l, sv); T = T[:int(qv['fr'][0])]
for k in range(sv[1], len(T) - 2, 3):
    d = T[k + 1, :2] - T[k, :2]; nrm = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-9); dv = np.hypot(TB[:, 0] - T[k, 0], TB[:, 1] - T[k, 1]).min()
    if dv < 8: continue
    for off in (-30, -22, -14, 14, 22, 30):
        px, py = T[k, 0] + off*nrm[0], T[k, 1] + off*nrm[1]
        print(k, T[k, :2].round(), 'dev', round(dv, 1), 'off', off, 'dB', round(np.hypot(TB[:, 0] - px, TB[:, 1] - py).min(), 1), 'dS', round(np.hypot(T[:, 0] - px, T[:, 1] - py).min(), 1), 'inb', g.inb((px, py), 50), 'dG', round(math.dist((px, py), l['G'])), 'dW', round(min(math.dist((px, py), w['p']) for w in l['worm'])), 'speed', round(np.hypot(*d)*60))
