# T147j 넓은 조작 표본으로 창·끔 비교(퍼즐만): python t147j_fine.py <in.json> <번호> [short]
import sys, json, copy, numpy as np, t147j_g as g, t147j_lay as LY
d = json.load(open(sys.argv[1])); (o, l, S) = d[int(sys.argv[2])] if isinstance(d, list) else ({}, d['l'], d['S']); short = len(sys.argv) > 3
X = LY.fine_X(l, S, 120, 1200 if short else 2400)
def R(l, X, key='w', **kw): return np.concatenate([g.go(l, g.fl_([x]+X[1:]), **kw)[key].reshape(len(x), -1) for x in np.array_split(X[0], 6)])
w = R(l, X); w0 = R(l, X, 'w0'); A = w.any(1); n = max(1, w.sum()); print('win', round(float(A.mean()), 3), 'cells', w.sum(), 'dens', round(float(w.sum()/max(1, A.sum())/w.shape[1]), 4), 'entry L', w0.any(1).mean().round(3), 'A share', (w.sum()/w0.sum()).round(2), 'both', ((A & (w0 & ~w).any(1)).sum()/A.sum()).round(2)); print(''.join('#' if a else '.' for a in A))
for nm, i in (('push1', 2), ('push2', 4)): v = R(l, g.z(X, i)); print('without', nm, v.sum(), 'L of A', ((v.any(1) & A).sum()/A.sum()).round(2))
v = R(l, X, worm=False); print('no plain wormhole', v.sum()); T = int(l['fuel']*60)
h = [X[0], np.arange(0, 330, 2), np.full(165, T + 40), np.zeros(165, int), np.zeros(165, int)]; v = R(l, h); print('hold cells', v.sum(), 'L of A', ((v.any(1) & A).sum()/A.sum()).round(2))
V = g.wins(X, w); B = sorted([(min(b[1]), b[0], b[1], b[2]) for s in range(4) for b in g.pick(l, V[np.random.default_rng(s).permutation(len(V))], 30, 300)], reverse=True)[:6]; print('best sols', B)
if not short:
    for nm, k in g.VAR + [('tg0', 0), ('sj0', 1), ('gs0', 2), ('mt0', 3), ('fl0', 4)]: v = R(g.bare(l, k) if nm[-1] == '0' else g.off(l, k), X); print(nm, 'win %.3f lost %.2f new %.2f' % (v.any(1).mean(), (w & ~v).sum()/n, (v & ~w).sum()/n))
