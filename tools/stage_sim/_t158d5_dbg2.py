import json, numpy as np, sim42, sim43
J = json.load(open('t158d_D.json')); D = J['D']; S = J['sol']; cA = J['cA']; CF = J['cf']
L = S[0][0]; lay = sim43.main1(D)
q = sim42.run(lay, [CF[0] + cA[1]], [CF[0] + cA[1] + cA[2]], L=L, maxf=3000, trace=True); tr = q['tr']
print('res', int(q['res'][0]), 'fr', int(q['fr'][0]), 'core', int(q['core_f'][0]), 'pt', int(q['pt'][0]), 'len', len(tr))
for f in range(0, len(tr), 40): print(f, round(float(tr[f][0][0]), 1), round(float(tr[f][1][0]), 1))
print(D['holeA'], D['roomA'], D['pointsA'])
