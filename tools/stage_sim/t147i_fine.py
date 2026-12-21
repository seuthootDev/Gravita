# T147i 넓은 조작 표본으로 창·끔 비교: python t147i_fine.py <in.json> <번호> [quick]
import sys, json, copy, numpy as np, t147i_g as g
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]; r = np.random.default_rng(11); T = int(round(l['fuel']*60)); m = 2400; Ls = np.arange(0, 3600, 25)
half = m//2; I = lambda a, b, n: r.integers(max(0, a), b, n)
X = [Ls, np.r_[I(0, 200, half), I(S[1]-45, S[1]+60, half)], I(3, T+1, m), np.r_[I(0, 320, half), I(S[3]-70, S[3]+70, half)], I(3, T+1, m)]
def R(l, X, mode=2): return np.concatenate([g.go(l, g.fl_([x]+X[1:]), mode)['res'].reshape(len(x), -1) for x in np.array_split(X[0], 6)])
w = R(l, X) == 1; A = w.any(1); print('win', round(float(A.mean()), 3), 'cells', w.sum(), 'dens', round(float(w.sum()/A.sum()/m), 4)); print(''.join('#' if a else '.' for a in A)); n = w.sum()
for nm, i in (('push1', 2), ('push2', 4)): v = R(l, g.z(X, i)) == 1; print('without', nm, v.sum(), v.any(1).mean().round(3))
v = R(l, X, 0) == 1; print('no wind element', v.sum())
hold = [Ls, np.arange(0, 330, 2), np.full(165, T + 40), np.zeros(165, int), np.zeros(165, int)]; v = R(l, hold) == 1; print('hold cells', v.sum(), 'L', v.any(1).mean().round(3))
for nm, k in g.VAR + [('sj0', 0), ('gs0', 1), ('fl0', 2), ('mt0', 3)]:
    l2 = copy.deepcopy(l)
    if nm[-1] == '0': l2['planets'][k]['ab'] = None
    else: l2 = g.off(l, k)
    v = R(l2, X) == 1; print(nm, 'win %.3f lost %.2f new %.2f' % (v.any(1).mean(), (w & ~v).sum()/n, (v & ~w).sum()/n))
l2 = copy.deepcopy(l); l2.pop('cs'); v = R(l2, X) == 1; print('nocomet win %.3f new %.2f' % (v.any(1).mean(), (v & ~w).sum()/n))
