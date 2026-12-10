# T96i: search2 점수(check)로 국소 탐색. python t96i_refine2.py <seed> <초>
import sys, time, numpy as np
seed, T = int(sys.argv[1]), float(sys.argv[2]); sys.argv = sys.argv[:1] + ['0', '0']
import t96i_search2 as Q
rng = np.random.default_rng(seed); t = time.time()
import t96i as I; cur = dict(I.FIN_KW)
bc = Q.check(cur); print('start', bc, flush=True)
while time.time()-t < T:
    kw = dict(cur); kw['M'] = (cur['M'][0]+int(rng.integers(-5, 6)), cur['M'][1]+int(rng.integers(-5, 6)))
    for k, s in (('phi', 1.0), ('h', 3), ('Lc', 25), ('st', 6), ('gx', 3), ('sb', 4)): kw[k] = round(cur[k] + rng.normal(0, s), 2)
    c = Q.check(kw)
    if c and c[0] > bc[0]: bc, cur = c, kw; print('%.4f ni %.4f b %.1f' % c[:3], 'star %.3f' % c[5], c[3], c[4], kw, flush=True)
print('BEST', bc, cur)
