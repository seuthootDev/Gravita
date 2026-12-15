# T132d Stage 94 확인·탐색(sim33, 배치 = t132d_lay). python t132d.py <cmd>
import sys, time, numpy as np, importlib
import sim33 as S
CODE = {0: 'T', 1: 'W', 2: 'p', 3: 'm', 4: 'o', 5: 'b', 6: 'h', 9: 's', 11: 'j', 16: 'P', 17: 'C'}
def Y_():
    import t132d_lay; return importlib.reload(t132d_lay)

def tab2(lay, L=0, As=range(0, 301, 2), maxf=1500, F=None, **kw):
    F = F or int(round(lay['fuel']*60)); As = np.asarray(list(As)); Ns = np.arange(1, F+1)
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    o = S.run(lay, L+AA, L+AA+NN, L=L, maxf=maxf, **kw)
    return (o['res'] == 1).reshape(len(As), len(Ns)), As, Ns, o['res'].reshape(len(As), len(Ns))

def ev(L=None, k=None, step=10):
    Y = Y_(); k = Y.ANSWER if k is None else k; L = Y.LAUNCH if L is None else L
    w, As, Ns, r = tab2(Y.main2(k), L=L)
    print('main2 k', k, 'L', L, 'WIN', w.sum(), 'hold', w[:, -1].sum())
    o0 = S.run(Y.main2(k), [0], [0], L=L, maxf=2400); print(' idle', CODE.get(int(o0['res'][0])), int(o0['fr'][0]))
    for i in range(0, len(As), step//2):
        ns = Ns[w[i]]
        print('  A%3d' % As[i], ('N %2d-%2d (%2d)' % (ns.min(), ns.max(), len(ns))) if len(ns) else '-          ', ''.join(CODE.get(int(c), '?') for c in r[i]))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'ev': ev(*(int(x) for x in a[1:]))
