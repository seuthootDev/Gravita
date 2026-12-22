import sys, json, numpy as np, t152e_g as g
P = json.load(open(sys.argv[1])); i = int(sys.argv[2]) if len(sys.argv) > 2 else 0; o, l, S = P[i]
q, T = g.xy(l, S); print('S', S, 'res', q['res'][0], 'fr', q['fr'][0], 'frz_f', q['frz_f'][0], 'jet_f', q['jet_f'][0], 'gun_f', q['gun_f'][0])
for nm, c in [('L', l['planets'][0]['p']), ('blue', l['planets'][1]['p']), ('bh', l['smbh'][0]['p']), ('G', l['G'])]:
    k = g.near(T, c); print(nm, c, 'k', k, 'd', round(float(np.hypot(*(T[k, :2] - np.array(c))))), 'v', round(float(np.hypot(*T[k, 2:]))))
print('push1', S[1], S[1] + S[2], 'push2', S[1] + S[2] + S[3], S[1] + S[2] + S[3] + S[4]); print('fuel', l['fuel'], 'vmax', l['vmax'], 'ship', l['ship'], 'v0', l['v0'])
print('turrets', [(t['kind'], t['p'], t['phase']) for t in l['turret']])
