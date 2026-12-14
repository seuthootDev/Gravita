import sys, numpy as np
exec(open('t93fix2_grid.py', encoding='utf-8').read().split('def runs')[0].split('Wn.setup()')[0])
g = np.load(sys.argv[1]); N0 = np.arange(10, 36); A = np.arange(170, 330); N1 = np.arange(4, 64)
src = open('t93fix2_grid.py', encoding='utf-8').read(); exec('def runs' + src.split('def runs')[1].split('R = ')[0])
R = [runs(g, ax) for ax in range(3)]
for ax, nm in enumerate(('n0', 'a', 'n1')):
    f = R[ax].argmax(); i, j, k = np.unravel_index(f, g.shape); print(nm, 'max', R[ax].max(), dict(n0=int(N0[i]), a=int(A[j]), n1=int(N1[k])), 'others', [R[x][i, j, k] for x in range(3)])
print('n0 with any win', [int(N0[i]) for i in range(len(N0)) if g[i].any()])
m2 = np.minimum(R[1], R[2]); print('a&n1 min best', m2.max())
for f in np.argsort(-m2.ravel())[:5]:
    i, j, k = np.unravel_index(f, g.shape); print(dict(n0=int(N0[i]), a=int(A[j]), n1=int(N1[k])), [R[x][i, j, k] for x in range(3)])
print('per n0: best min(a,n1) and where')
for i in range(len(N0)):
    f = m2[i].argmax(); j, k = np.unravel_index(f, m2[i].shape); print(int(N0[i]), int(m2[i].max()), int(A[j]), int(N1[k]))
