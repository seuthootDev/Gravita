import numpy as np, collections, t132i_s as S
r = np.random.default_rng(7); c = 0; cnt = collections.Counter()
while c < 40:
    l = S.gen(r)
    if not l: continue
    c += 1; P = S.per(l); nm = int(l['fuel']*60); fx = l['planets'][3]['p'][0]
    for L in range(0, P, 8):
        for N1 in (0, nm//2, nm):
            q, xy = S.trace(l, L, N1)
            b = ('up' if q['frost_f'][0] > 0 else '') + ('dn' if q['sprite_f'][0] > 0 else '')
            cnt[(b, int(q['res'][0]), bool(xy[:, 0].max() > fx - 220))] += 1
for k, v in sorted(cnt.items(), key=lambda t: -t[1])[:20]: print(k, v)
S.SGI = 0; cnt = collections.Counter(); c = 0
while c < 40:
    l = S.gen(r)
    if not l: continue
    c += 1; P = S.per(l); nm = int(l['fuel']*60); fx = l['planets'][3]['p'][0]
    for L in range(0, P, 8):
        for N1 in (0, nm//2, nm):
            q, xy = S.trace(l, L, N1)
            b = ('up' if q['frost_f'][0] > 0 else '') + ('dn' if q['sprite_f'][0] > 0 else '')
            cnt[(b, int(q['res'][0]), bool(xy[:, 0].max() > fx - 220))] += 1
print('inner')
for k, v in sorted(cnt.items(), key=lambda t: -t[1])[:12]: print(k, v)
