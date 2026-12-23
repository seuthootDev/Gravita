# T152g 4th: full-sample star/WIN at SP + item (giant ability_off) only-with-item solution
import sys, json, numpy as np, t152g_g as f
g = f.g; o, l, S = json.load(open('t152g_c.json'))[0]; TK = f.tk(l); SP = (1440., 170.)
r = np.random.default_rng(11); m = 3000; I = lambda a, b: r.integers(a, b, m); X = [np.arange(0, f.PER, 4), I(0, 160), I(3, TK + 1), I(0, 320), I(3, TK + 1)]
def W(l): return np.concatenate([f.go(l, g.fl_([x] + list(X[1:])))['res'].reshape(len(x), -1) for x in np.array_split(X[0], 8)]) == 1
w = W(l); V = g.wins(X, w); got = f.go(dict(l, star=SP), V.T)['got']; print('star/WIN', round(float(got.mean()), 3), 'wins', len(V))
for nm, S_ in (('base', [260, 127, 9, 34, 22]), ('star', [260, 124, 9, 36, 23])):
    q = f.go(dict(l, star=SP), [[v] for v in S_]); print(nm, int(q['res'][0]), int(q['fr'][0]), bool(q['got'][0]), round(float(q['used'][0]), 2))
lw = g.off(l, ('sun', 0)); w1 = W(lw); print('item window', w.any(1).mean(), '->', w1.any(1).mean())
keep = w1 & ~w.any(1)[:, None]; Vi = g.wins(X, keep); print('item-only wins', len(Vi))
B = sorted([(min(min(b), 12), sum(min(z, 15) for z in b), b, v) for _, b, v in g.pick(lw, Vi, 30, 400)], key=lambda z: (-z[0], -z[1]))[:4]
for b in B: print('item', b, 'no-item res', int(f.go(l, [[v] for v in b[3]])['res'][0]))
