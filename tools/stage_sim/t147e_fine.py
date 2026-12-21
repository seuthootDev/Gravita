# T147e 마감 수치: 창·끔 비교·아이템 방치·지름길·해법/별/아이템 해법 후보(조작 띠). python t147e_fine.py
import copy, numpy as np, t147e_g as g, t147e_lay as LY
MF = 1700; l = LY.base(); X = LY.tank(g.samples(LY.SOL, 108000, seed=9)); K = len(X[1])
def ev(l, X=X, key=('res', 'warped')):
    q = g.F.run(l, np.repeat(X[0], len(X[1])), *[np.tile(x, len(X[0])) for x in X[1:]], maxf=MF); return [q[k].reshape(len(X[0]), -1) for k in key] + [q]
w, W, Q = ev(l); w = w == 1; n = w.sum(); Lw = w.any(1).mean(); print('Lw', Lw.round(3), 'L', X[0][w.any(1)].tolist(), 'dens', (n/w.any(1).sum()/K).round(4), 'fuel used pct', np.percentile(Q['used'].reshape(w.shape)[w], [5, 50, 95]).round(2))

def idle(l): return int((g.F.run(l, np.arange(720), 0, 0, 0, 0, maxf=MF)['res'] == 1).sum())
print('idle', idle(l))
nm = ['frb', 'jet', 'blue', 'tgf', 'f1', 'f2', 'f3', 'f4']
for i, a in enumerate(nm):
    o = {}
    for it in ('ability_off', 'gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert'):
        q = copy.deepcopy(l); q['planets'][i]['item'] = it; o[it] = idle(q)
    print('idle item', a, o)
for k, i, a in [('planets', 0, 'frb'), ('planets', 1, 'jet'), ('planets', 2, 'blue'), ('planets', 3, 'tgf'), ('refl', 0, 'refl'), ('geo', 0, 'car'), ('storm', 0, 'hu')]:
    w2 = ev(g.off(l, k, i))[0] == 1; print('off', a, 'idle', idle(g.off(l, k, i)), 'keep', round(float((w & w2).sum()/n), 2), 'new', round(float((w2 & ~w).sum()/n), 2), 'Lw', w2.any(1).mean().round(3))
a1 = np.repeat(np.arange(0, 190, 4), 11); n1 = np.tile(np.arange(4, 48, 4), 48); z = a1*0; s1 = ev(l, (X[0], a1, n1, z, z))[0] == 1; print('single Lw', s1.any(1).mean().round(3), 'share', s1.mean().round(5), 'full share', w.mean().round(5))
import t147e_an as an
def bands(l, S, need=None): return g.bands(l, S, tank=48, maxf=MF)
def pick(l, w, X, k=40, m=8000):
    i, j = np.where(w); V = np.stack([X[0][i], X[1][j], X[2][j], X[3][j], X[4][j]], 1); r = np.random.default_rng(0).permutation(len(V))[:600]
    sc = np.array([(np.abs(V - V[q]) <= (20, 9, 5, 9, 6)).all(1).sum() for q in r]); o = []
    for q in r[np.argsort(-sc)][:k]: b = bands(l, V[q].tolist()); o.append((min(b), sum(b), b, V[q].tolist(), round((V[q][2] + V[q][4])/48, 2)))
    return sorted(o, key=lambda x: (-x[0], -x[1]))
if __name__ == '__main__':
    print('SOL', *pick(l, w & (W == 1), X)[:5], sep='\n '); lj = g.off(l, 'planets', 1); wj = ev(lj)[0] == 1; m = wj & ~w.any(1)[:, None]; print('ITEM jet_off', *pick(lj, m, X, 25)[:4], sep='\n ')
