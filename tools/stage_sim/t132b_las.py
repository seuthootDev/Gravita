import sys, numpy as np, sim33, t132b_lay as T
T.SHIP = (100.0, 450.0); T.V0 = (150.0, 0.0)
for spec in sys.argv[1:]:
    x, y, aim, reach = map(float, spec.split(','))
    las = dict(p=(x, y), aim=aim, reach=reach, period=240, phase=0.0)
    l = T.lay(geo=None, bh=None, big=None, laser=las)
    Ls = np.arange(0, 240)
    ok0 = []; okany = []
    for L in Ls:
        N = np.arange(0, 25, 2)
        r = sim33.run(l, np.full(len(N), L+10), L+10+N, L=L, maxf=L+260)
        ok0.append(r['res'][0] != 15); okany.append((r['res'] != 15).any())
    print(spec, 'N1=0 window %.2f' % np.mean(ok0), 'any N1 %.2f' % np.mean(okany), 'ok0 L', [int(v) for v in Ls[np.array(ok0)]][::10])
