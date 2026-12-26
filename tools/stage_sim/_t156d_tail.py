# 넷째 바퀴: 자기꼬리 행성 꼬리·설치 자기꼬리 꼬리 각을 바꿔 겹침(tools/mag_overlap 근사)을 없애고 본 맵 2 격자가 얼마나 바뀌는지 잼
import sys, json, copy, math, numpy as np, t156d_mv, t156d_g as g
sys.path.insert(0, '../'); import mag_overlap as MO
o, l, S = json.load(open('t156d_m4.json'))[0]; SOL = [54, 141, 20, 0, 0]; STAR = [478, 147, 18, 0, 0]; SP = (745.9, 358.6)
mp = l['planets'][0]; t = l['turret'][0]; dc = g.dep_c(t)
def zones(l_):
    mp = l_['planets'][0]; t = l_['turret'][0]; dc = g.dep_c(t)
    return [('mp', 'magtail', mp['p'][0], mp['p'][1], MO.BODY[mp['cls']] + 90.0, mp['tail']), ('dz', 'magtail', dc[0], dc[1], float(t['dep']['r']), t['dep']['tail'])]
print('now overlap', MO.overlap(*zones(l)), 'mp', mp, 'dep', t['dep'], 'dc', dc)
Ls, a, n, R0 = g.grid(l, 2, Ls=np.arange(0, g.PER, 4)); W0 = R0 == 1; print('base wins', int(W0.sum()))
res = []
for which in ('mp', 'dz'):
    for d in range(-60, 61, 5):
        l2 = copy.deepcopy(l)
        if which == 'mp': l2['planets'][0]['tail'] = round(mp['tail'] + d, 1)
        else: l2['turret'][0]['dep']['tail'] = round(t['dep']['tail'] + d, 1)
        if MO.overlap(*zones(l2)): continue
        W = g.grid(l2, 2, Ls=np.arange(0, g.PER, 4))[3] == 1; ch = int((W ^ W0).sum())
        qb = g.go(dict(l2, star=SP), [[x] for x in SOL], 2); qs = g.go(dict(l2, star=SP), [[x] for x in STAR], 2)
        print(which, d, 'wins', int(W.sum()), 'changed', ch, 'base', int(qb['res'][0]), bool(qb['got'][0]), 'star', int(qs['res'][0]), bool(qs['got'][0]), flush=True)
