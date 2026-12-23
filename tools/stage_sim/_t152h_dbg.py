import json, sys, numpy as np, t152h_g as G, t152c_g as g
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2]) if len(sys.argv) > 2 else 0]
X = G.X_(l); w, q = G.Wn(l, X); n = w.sum(); print('S', S, 'fuel', l['fuel'], 'n', n)
F = g.fl_(X); win = q['res'] == 1
print('wins: cap', (q['cap_n'][win] > 0).mean(), 'warped', (q['warped'][win] > 0).mean(), 'N1+N2>T', ((F[2] + F[4])[win] > g.tk(l)).mean())
w2, q2 = G.Wn(g.rm(l, ('turret', 0)), X); print('no tanker wins', w2.sum(), 'cap in base sample', (q['cap_n'] > 0).mean())
q0 = G.go(l, [[s] for s in S]); print('base res', q0['res'], 'cap', q0['cap_n'], 'warp', q0['warped'], 'fuel', q0['fuel'])
Fw = [f[win] for f in F]
print('win N1 mean', Fw[2].mean(), 'T', g.tk(l), 'N1 hist', np.histogram(Fw[2], bins=6)[0], 'N2 hist', np.histogram(Fw[4], bins=6)[0])
print('win a1 hist', np.histogram(Fw[1], bins=8, range=(0, 150))[0], 'gap hist', np.histogram(Fw[3], bins=8, range=(0, 300))[0])
print('fuel used wins', np.histogram(q['used'][win], bins=6)[0])
