import json, numpy as np, t132i_s as S
r = np.random.default_rng(5); c = 0
import collections; cnt = collections.Counter()
while c < 4:
    l = S.gen(r)
    if not l: continue
    c += 1; P = S.per(l); nm = int(l['fuel']*60)
    for L in range(0, P, 10):
        for N1 in (0, nm//2, nm):
            q, xy = S.trace(l, L, N1, 0, 0)
            cnt[(int(q['res'][0]), int(xy[:, 0].max() > 1050))] += 1
    json.dump(l, open('../../_tmp/t132i/g%d.json' % c, 'w'))
print(cnt)
