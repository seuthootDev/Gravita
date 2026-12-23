import copy, os, sys, time, numpy as np, t152h_g as G, t152c_g as g
r = np.random.default_rng(int(sys.argv[1])); G.DL = time.time() + 200
def build():
    c = G.st0(r, None)
    for f, n in G.STG[:6]:
        for _ in range(8):
            x = f(r, copy.deepcopy(c))
            if x: c = x; break
        else: return None
    return c
for it in range(3):
    c = None
    while c is None: c = build()
    l, S = c['l'], c['S']; t = g.tk(l); kf = c['kf']; print('S', S, 'T', t, 'vmax', l['vmax'], 'a2', c['a2'], 'kw', c['kw'], 'kf', kf)
    for n2 in range(0, t + 1, 4):
        q, T = G.xy(l, S[:4] + [n2]); sp = np.hypot(T[:, 2], T[:, 3]); k = min(len(T) - 1, kf + 120)
        print(' ', n2, 'res', q['res'][0], 'warp', q['warped'][0], 'cap', q['cap_n'][0], 'v@kw', round(sp[min(len(sp)-1, c['kw'])]), 'pos@kf+120', np.round(T[k, :2]))
