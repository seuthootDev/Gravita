import json, numpy as np, sim36, _inb_s111 as M
rel = (8,36,212,233)
for k in range(5):
    l = M.lay(); l['comet'][k]['item'] = 'ability_off'
    s = ''
    for L in range(0, 480, 2):
        q = sim36.run(l, [L+rel[0]], [L+rel[1]], A2=[L+rel[2]], B2=[L+rel[3]], L=L, maxf=L+1300)
        s += '#' if q['res'][0] == 1 else '.'
    print(k, s)
# idle
l = M.lay(); bad = []
for L in range(0, 1200, 1):
    q = sim36.run(l, [0], [0], L=L, maxf=L+1600)
    if q['res'][0] == 1: bad.append(L)
print('idle wins', bad[:20], len(bad))
