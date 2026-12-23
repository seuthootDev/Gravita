import json, sys, numpy as np, t152h_g as G, t152c_g as g
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]; t = g.tk(l); a2 = S[1] + S[2] + S[3]
n1, n2 = np.meshgrid(np.arange(t + 1), np.arange(t + 1), indexing='ij'); n1 = n1.ravel(); n2 = n2.ravel(); m = len(n1)
for nm, L in (('tank', l), ('notank', g.rm(l, ('turret', 0)))):
    q = G.go(L, [np.full(m, S[0]), np.full(m, S[1]), n1, a2 - S[1] - n1, n2]); w = (q['res'] == 1).reshape(t + 1, t + 1)
    print(nm, 'wins', w.sum(), 'S', S, 'T', t)
    for i in range(0, t + 1): print('%2d ' % i + ''.join('#' if x else '.' for x in w[i]))
