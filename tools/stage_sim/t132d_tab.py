import sys, numpy as np, sim33 as S, t132d_lay as Y
L = int(sys.argv[1]); a0, a1 = int(sys.argv[2]), int(sys.argv[3])
F = int(round(Y.FUEL*60)); lay = Y.main2(Y.ANSWER); lay['star'] = Y.STAR
As = np.arange(a0, a1); Ns = np.arange(1, F+1); AA, NN = np.meshgrid(As, Ns, indexing='ij')
o = S.run(lay, L+AA.ravel(), L+AA.ravel()+NN.ravel(), L=L, maxf=1300)
r = o['res'].reshape(AA.shape); g = o['got'].reshape(AA.shape)
C = {0: 'T', 1: 'W', 2: 'p', 3: 'm', 4: 'o', 9: 's', 11: 'j'}
for i, a in enumerate(As):
    print('A%3d' % a, ''.join(('*' if g[i, j] else 'W') if r[i, j] == 1 else C.get(int(r[i, j]), '?') for j in range(F)))
