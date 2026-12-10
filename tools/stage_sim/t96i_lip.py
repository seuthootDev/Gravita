# T96i: 입구 턱(lip) 판 하나 무작위 탐색 — 별 진입(가파르게 떨어지는 왼쪽 진입)을 통로로 꺾는다. python t96i_lip.py <seed> <초>
import sys; seed, T = int(sys.argv[1]), float(sys.argv[2]); sys.argv = sys.argv[:1] + ['0', '0']
import t96i as I, t96i_search2 as Q, numpy as np, time
t = time.time(); rng = np.random.default_rng(seed); best = None
while time.time()-t < T:
    nt, nb = ((4, 3), (3, 3), (3, 4))[int(rng.integers(0, 3))]
    lip = (float(rng.uniform(955, 1010)), float(rng.uniform(200, 270)), float(rng.uniform(35, 65)), float(rng.uniform(40, 110)))
    kw = dict(I.FIN_KW, nt=nt, nb=nb, lip=lip, sb=float(rng.uniform(0, 60)))
    c = Q.check(kw)
    if c and (best is None or c[0] > best[0][0]): best = (c, kw); print('%.4f ni %.4f b %.1f star %.3f' % (c[0], c[1], c[2], c[5]), c[3], c[4], kw, flush=True)
print('done %.0fs' % (time.time()-t))
