# T96i: 입구 턱 포함 국소 탐색(점수 = search2 check: min(전체, 별) 입력 없이 Goal + 튕김 − 끝없음). python t96i_refine3.py <seed> <초>
import sys; seed, T = int(sys.argv[1]), float(sys.argv[2]); sys.argv = sys.argv[:1] + ['0', '0']
import t96i as I, t96i_search2 as Q, numpy as np, time
t = time.time(); rng = np.random.default_rng(seed)
cur = dict(I.FIN_KW, nt=3, nb=3, sb=40.0, lip=(985.0, 235.0, 40.0, 100.0))
bc = Q.check(cur, soft=True); print('start', bc, flush=True)
while bc and time.time()-t < T:
    kw = dict(cur); kw['M'] = (cur['M'][0]+int(rng.integers(-4, 5)), cur['M'][1]+int(rng.integers(-4, 5)))
    for k, s in (('phi', 1.0), ('h', 3), ('Lc', 20), ('st', 6), ('gx', 3), ('sb', 6)): kw[k] = round(cur[k] + rng.normal(0, s), 2)
    kw['lip'] = tuple(round(a + rng.normal(0, s), 1) for a, s in zip(cur['lip'], (5, 5, 3, 10)))
    c = Q.check(kw, soft=True)
    if c and c[0] > bc[0]: bc, cur = c, kw; print('%.4f ni %.4f b %.1f star %.3f' % (c[0], c[1], c[2], c[5]), c[3], c[4], kw, flush=True)
print('BEST', bc, cur)
