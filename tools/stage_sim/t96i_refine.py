# T96i: 최선 후보 주변 국소 탐색. python t96i_refine.py <seed> <초>
import t96i as I, numpy as np, time, sys
t = time.time(); rng = np.random.default_rng(int(sys.argv[1])); T = float(sys.argv[2])
cur = dict(M=(1020, 195), phi=30.68, h=95.09, Lc=404.45, nt=3, nb=4, st=51.4, gx=-19.02, sb=-40.0)
def score(kw):
    lay = I.build(**kw)
    if lay['G'][1] > 560: return -1, None
    e = I.evaluate(lay, quick=True)
    if e['new_win'] or e['new_endless']: return -1, e
    return e['noinput'] - 0.002*e['noinput_res'].get(0, 0), e
bs, be = score(cur); print('start %.4f' % bs, be, flush=True)
while time.time()-t < T:
    kw = dict(cur); kw['M'] = (cur['M'][0]+int(rng.integers(-6, 7)), cur['M'][1]+int(rng.integers(-6, 7)))
    for k, s in (('phi', 1.5), ('h', 4), ('Lc', 30), ('st', 8), ('gx', 4), ('sb', 10)): kw[k] = round(cur[k] + rng.normal(0, s), 2)
    if rng.random() < 0.2: kw['nt'], kw['nb'] = (3, 4) if rng.random() < 0.5 else (4, 3)
    s, e = score(kw)
    if s > bs: bs, be, cur = s, e, kw; print('%.4f' % s, e, kw, flush=True)
print('BEST %.4f' % bs, be, cur)
