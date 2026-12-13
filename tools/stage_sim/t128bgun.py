# T128b 건 자리 고르기: 행성 M 둘레 각도 a(같은 reach → 같은 박자) → 답 WIN 수·건 끔 WIN·WIN 길과 건 최소 거리. python t128bgun.py
import numpy as np, sim33, t128b_lay as Y, t128bx as X
R = Y.GUN['reach'] + 50.0
for a in range(-180, 180, 20):
    p = (Y.PM[0] + R*np.cos(np.radians(a)), Y.PM[1] + R*np.sin(np.radians(a)))
    if not (40 < p[0] < 1112 and 40 < p[1] < 608): continue
    g = dict(Y.GUN, p=p, aim=(a + 180) % 360)
    Y.GUN = g; lay = Y.main2(0)
    t, Ns = X.tab(lay, Ls=range(0, 300, 10)); toff, _ = X.tab(dict(lay, turret=[Y.gun(True)]), Ls=[0])
    # WIN 길 표본과 건 거리
    L = 30; As = np.arange(0, 61, 6); AA, NN = [q.ravel() for q in np.meshgrid(As, Ns, indexing='ij')]
    o = sim33.run(lay, L+AA, L+AA+NN, L=L, maxf=L+700, trace=True); w = np.where(o['res'] == 1)[0]
    xs = np.array([q[0] for q in o['tr']]); ys = np.array([q[1] for q in o['tr']]); md = 1e9
    for e in w:
        n = o['fr'][e]-L; md = min(md, np.hypot(xs[:n, e]-p[0], ys[:n, e]-p[1]).min())
    print('a %4d p (%.1f, %.1f) win %d L %d gunoff %d mind %.0f' % (a, p[0], p[1], t.sum(), t.any((1, 2)).sum(), toff.sum(), md), flush=True)
