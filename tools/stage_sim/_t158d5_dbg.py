import json, math, numpy as np, sim42, sim43
J = json.load(open('t158d_D.json')); D = J['D']; S = J['sol']
for nm, lay, s in (('m1', sim43.main1(D), S[0]), ('m2', sim43.main2(D, 0), S[1]), ('m3', sim43.main3(D, 0, 0), S[2])):
    L, a, n = s; q = sim42.run(lay, [L + a], [L + a + n] if n else [L + a], L=L, maxf=3000, trace=True); tr = q['tr']
    print(nm, 'res', int(q['res'][0]), 'fr', int(q['fr'][0]), 'len', len(tr))
    for f in (100, 200, 234, 300, 400, 500):
        if f < len(tr): print('  f', f, round(float(tr[f][0][0]), 1), round(float(tr[f][1][0]), 1))
print('planets', [(p['p'], p.get('cls'), p.get('ab')) for p in D['base']['planets']])
