# T152g 4th: win window by L + best solution per L lump
import sys, json, numpy as np, t152g_g as f
g = f.g; o, l, S = json.load(open('t152g_c.json'))[0]; TK = f.tk(l)
r = np.random.default_rng(11); m = 3000; I = lambda a, b: r.integers(a, b, m); X = [np.arange(0, f.PER, 4), I(0, 160), I(3, TK + 1), I(0, 320), I(3, TK + 1)]
w = np.concatenate([f.go(l, g.fl_([x] + list(X[1:])))['res'].reshape(len(x), -1) for x in np.array_split(X[0], 8)]) == 1
A = w.any(1); print(''.join('#' if a else '.' for a in A)); print('per-L counts', [(int(X[0][i]), int(w[i].sum())) for i in np.where(A)[0]])
V = g.wins(X, w)
def top(l, V, k): return sorted([(min(min(b), 12), sum(min(z, 15) for z in b), b, v) for _, b, v in g.pick(l, V, k, 400)], key=lambda z: (-z[0], -z[1]))
# lumps
idx = np.where(A)[0]; lumps = np.split(idx, np.where(np.diff(idx) > 2)[0] + 1)
for lu in lumps:
    Ls = X[0][lu]; Vl = V[(V[:, 0] >= Ls.min()) & (V[:, 0] <= Ls.max())]; print('lump', Ls.min(), Ls.max(), len(Vl), top(l, Vl, 15)[:2] if len(Vl) > 3 else '')
