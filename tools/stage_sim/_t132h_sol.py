import numpy as np, sim33, t132h_lay as Y
lay = dict(Y.main2(Y.ANSWER), star=Y.STAR); F = 48; Ns = np.arange(1, F+1)
for L in (30, 40, 50):
    print('L', L)
    for a in range(0, 130, 6):
        o = sim33.run(lay, L+a+0*Ns, L+a+Ns, L=L, maxf=L+1300)
        print('  A%3d' % a, ''.join(('*' if g else 'W') if r == 1 else '.' for r, g in zip(o['res'], o['got'])))
