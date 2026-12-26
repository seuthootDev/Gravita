import sys, json, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]
Ls, a, n, R = g.grid(l, 2, Ls=np.arange(0, g.PER, 2), A=np.arange(0, 151, 3), st=1); w = R == 1
print('Lw', round(float(w.any(1).mean()), 3), 'L runs with win:', [int(x) for x in Ls[w.any(1)]][:200])
i, j = np.where(w[Ls <= 300]); V = np.stack([Ls[i], a[j], n[j], 0*i, 0*i], 1); V = V[np.random.default_rng(1).permutation(len(V))[:120]]
B = sorted(((min(b), b, v.tolist(), round(v[2]/g.tk(l), 2)) for v in V for b in [g.bands(l, v.tolist())]), key=lambda t: (-t[0], t[3]))
for x in B[:10]: print(x)
