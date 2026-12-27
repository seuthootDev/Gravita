import json, numpy as np, sim42, sim43
J = json.load(open('t158d_D.json')); D = J['D']
for L in (0, 275):
    for lay, nm in ((sim43.main1(D), 'm1'), (dict(sim43.main1(D), fuel=0.0), 'm1 f0')):
        q = sim42.run(lay, [0], [0], L=L, maxf=3000, trace=True); print(nm, 'L', L, 'res', int(q['res'][0]), 'fr', int(q['fr'][0]))
