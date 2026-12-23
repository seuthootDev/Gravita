import json, numpy as np, t152c_g as g, t152h_g as h, t152h_fast as F
exec(open('_t152h_l7.py', encoding='utf-8').read().split('LS = ')[0])
for L, N2V in ((90, 40), (240, 40), (240, 60), (1956, 40)):
    q = F.run(l, L, M[:, 0], M[:, 1], np.maximum(G_, 0), N2V, maxf=1000); w = ((q['res'] == 1) & okg).reshape(sh); rl = runlen(w)
    for bt in (4, 5, 6): print(L, bt, int((rl >= bt).sum()))
    c = np.argwhere(rl >= 5); c = c[np.argsort(-rl[tuple(c.T)])][:8]
    for k in c:
        s = [L, int(A1[k[0]]), int(N1[k[1]]), int(A2[k[2]] - A1[k[0]] - N1[k[1]]), N2V]; print(s, int(rl[tuple(k)]), g.bands(l, s), bool(F.run(l, *[[x] for x in s], maxf=1000)['got'][0]))
