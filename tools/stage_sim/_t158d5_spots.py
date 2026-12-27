# 틀린 요소 자리: 모든 몸체·영역에서 160 넘게, 세 층 기본 해법 길에서 90 넘게
import json, math, numpy as np, sim42, sim43
J = json.load(open('t158d_D.json')); D = J['D']; S = J['sol']; cA, cB, CF = J['cA'], J['cB'], J['cf']; B = D['base']
P = []
for lay, s, rc, cf in ((sim43.main1(D), S[0], cA, CF[0]), (sim43.main2(D, 0), S[1], cB, CF[1]), (sim43.main3(D, 0, 0), S[2], None, 0)):
    L, a, n = s; q = sim42.run(lay, [L + a], [L + a + n] if n else [L + a], L=L, maxf=1500, trace=True)
    P += [(float(t[0][0]), float(t[1][0])) for t in q['tr'] if t[0][0] < 1700]
P = np.array(P)
ob = [p['p'] for p in B['planets'] if p['p'][0] < 2000] + [t['p'] for t in B['turret']] + [B['sun'][0]['p'], B['smbh'][0]['p'], D['holeA'], D['holeB'], B['G'], B['ship']] + [w['p'] for w in B['worm']] + [D['elemsA'][0]['refl'][0]['p'], D['elemsB'][0]['wind'][0]['p'], [1195.7, 287.7]]
rad = {tuple(B['sun'][0]['p']): 330, tuple(B['smbh'][0]['p']): 260}
out = []
for x in range(120, 1500, 40):
    for y in range(120, 800, 40):
        d_ob = min(math.dist((x, y), o) - rad.get(tuple(o), 0) for o in ob); d_p = np.min(np.hypot(P[:, 0] - x, P[:, 1] - y))
        if d_ob > 160 and d_p > 100: out.append((round(min(d_ob, d_p)), x, y))
out.sort(reverse=True); print(len(out)); print(out[:25])
