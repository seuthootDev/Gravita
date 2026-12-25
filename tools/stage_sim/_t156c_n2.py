# T156c: 해법의 N2를 줄여 연료 <= .9로 이기는지 (각 후보)
import sys, json, numpy as np, t156c_g as G, t152c_g as g
f, i = sys.argv[1], int(sys.argv[2])
o, l, S = json.load(open(f))[i]
s, m = G.ev(l, True); sv = m['sol']; t = g.tk(l); print('ev', {k: m[k] for k in ('bd','fu','nd2','Lw','np1','nw')}, 'sol', sv, 'tk', t, 'S', S, flush=True)
for base in (sv, S):
    N2s = np.arange(1, int(1.6*t)); X = [[base[0]]*len(N2s), [base[1]]*len(N2s), [base[2]]*len(N2s), [base[3]]*len(N2s), list(N2s)]
    q = G.go(l, X); r = q['res']; X2 = G.go(g.rm(l, ('turret', G.TK)), X)['res']
    win = N2s[r == 1]; print('base', base, 'win N2', win.min() if len(win) else None, win.max() if len(win) else None, 'count', len(win), 'fu at min', round((base[2] + win.min())/(1.25*t), 2) if len(win) else None)
    print('   nocapsule win N2', N2s[X2 == 1][:5], (X2 == 1).sum())
