# T128b 별 칸 정밀: 별 WIN이 어떤 L·A·N에서 나오나 + 기본 해법은 별 안 먹나. python t128bstar2.py x y [L A N]
import sys, numpy as np, sim33, t128b_lay as Y
st = (float(sys.argv[1]), float(sys.argv[2])); lay = dict(Y.main2(0), star=st)
Ls = np.arange(0, 300, 5); As = np.arange(0, 121, 3); Ns = np.arange(1, int(Y.FUEL*60)+1)
S = []; W = []
for L in Ls:
    AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
    o = sim33.run(lay, L+AA, L+AA+NN, L=int(L), maxf=int(L)+1100)
    w = o['res'] == 1; s = w & o['got'].astype(bool)
    W += [(L, a, n) for a, n in zip(AA[w], NN[w])]; S += [(L, a, n) for a, n in zip(AA[s], NN[s])]
W = np.array(W); S = np.array(S)
print('star/win %d/%d = %.2f' % (len(S), len(W), len(S)/len(W)))
for nm, M in (('win', W), ('star', S)):
    print(nm, 'L', sorted(set(M[:, 0].tolist()))[:3], '..', 'T=L+A mean %.0f' % (M[:, 0]+M[:, 1]).mean(), 'N mean %.1f' % M[:, 2].mean(), 'N min', M[:, 2].min())
if len(sys.argv) > 3:
    L, A, N = map(int, sys.argv[3:6]); o = sim33.run(lay, [L+A], [L+A+N], L=L, maxf=L+1500)
    print('sol', o['res'][0], o['fr'][0], 'fuel %.3f' % o['fuel'][0], 'star', bool(o['got'][0]))
