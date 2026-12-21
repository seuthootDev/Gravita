# T147d 고운 확인(배치 t147d_c.json, sim40 묶음, 밀기 하나). python t147d_m.py m2 | goal
import os; os.environ.setdefault('NUMBA_NUM_THREADS', '12')
import sys, json, numpy as np, t147d_g as g, t147d_fast as fast, t147d_x as x
c = json.load(open('t147d_c.json')); TF = 1.2
def grid(l, code, A, N, step=2, maxf=750):
    AA, NN = g.mk(A, N); return np.concatenate([fast.run(l, AA, NN, Ls, maxf)['res'] == code for Ls in np.array_split(np.arange(0, 240, step), 12)]).reshape(-1, len(A), len(N))
if __name__ == '__main__':
    if sys.argv[1] == 'm2':
        A = np.arange(0, 241, 4); N = np.arange(0, 49, 2); W = grid(g.lay(c, 2), 1, A, N, 4); w = W.any((1, 2)); print('main2 single w %.3f' % w.mean(), W.sum(), 'idle', W[:, :, 0].sum(), x.bar(w)); print('A', A[W.any((0, 2))], 'N', N[W.any((0, 1))], 'hold', W[:, :, -1].any(1).mean())
        for nm, kw in (('sj', dict(sj='ability_off')), ('bl', dict(bl='ability_off')), ('tg', dict(tg='ability_off')), ('pul', dict(pul=False)), ('refl', dict(refl=False))):
            V = grid(g.lay(c, 2, **kw), 1, A, N, 4); print(' ', nm, 'w %.3f keep %.2f new %.2f' % (V.any((1, 2)).mean(), (V & W).sum()/W.sum(), (V & ~W).sum()/W.sum()))
    if sys.argv[1] == 'goal':
        for G in [c['G']] + [json.loads(v) for v in sys.argv[2:]]:
          l = g.lay(dict(c, G=G), 1); l['fuel'] = TF; T = int(TF*60); n = 0
          for a in np.array_split(np.arange(0, 151), 6):
              n += int(grid(l, 1, a, np.arange(0, T+1), 1, 1300).sum())
          print('main1 goal', G, n, flush=True)
