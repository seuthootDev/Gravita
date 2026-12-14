import numpy as np, sim33, t132a_lay as T
A = np.arange(0, 120, 3); N = np.arange(0, 24)
PA = np.repeat(A, len(N)); PN = np.tile(N, len(A))
r = sim33.run(T.lay(), PA, PA + PN, maxf=900, trace=True)
B = (r['board_f'] >= 0).reshape(len(A), len(N))
R = r['res'].reshape(len(A), len(N))
for i, a in enumerate(A):
    print('%3d' % a, ''.join('B' if B[i, j] else {2: 'p', 4: '.', 8: 'h', 0: 't'}.get(R[i, j], '?') for j in range(len(N))))
e = np.where(r['board_f'] >= 0)[0]
print('board_f', r['board_f'][e].min(), r['board_f'][e].max(), 'exit_f', r['exit_f'][e].min(), r['exit_f'][e].max())
T_ = len(r['tr'])
for k in e[:: max(1, len(e)//8)]:
    f = r['exit_f'][k]
    if f > 0 and f < T_: print(PA[k], PN[k], 'exit', f, np.round([r['tr'][f][0][k], r['tr'][f][1][k], r['tr'][f][2][k], r['tr'][f][3][k]], 1), r['res'][k])
