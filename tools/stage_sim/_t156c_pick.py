# T156c 마감: WAD 후보에서 띠 >= 6 · 연료 <= .9 해법 찾기
import sys, json, numpy as np, t156c_g as G, t152c_g as g
f, i = sys.argv[1], int(sys.argv[2])
o, l, S = json.load(open(f))[i]
X = G.X_(l, m=500); w, q = G.Wn(l, X); n = int(w.sum()); print('n', n, 'Lw', w.any(1).mean().round(3), 'fuel', l['fuel'], 'tk', g.tk(l))
V = g.wins(X, w); rr = np.random.default_rng(7); V = V[rr.permutation(len(V))]
t = g.tk(l); good = []
for v in V[:int(sys.argv[3]) if len(sys.argv) > 3 else 80]:
    v = v.tolist(); fu = G.fuel_use(l, v)
    if fu > .9: continue
    b = g.bands(l, v); nd2 = int(G.go(g.rm(l, ('turret', G.TK)), [[x] for x in v])['res'][0] == 1)
    print(v, 'fu', round(fu, 2), 'bd', b, 'nd2', nd2, flush=True)
    if min(b) >= 6 and not nd2: good.append((v, b, fu))
print('GOOD', good)
