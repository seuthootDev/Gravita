# T152c: 극저온탄이 같은 자리·프레임에 맞되 뒤에서 길을 따라오게(같은 방향) 포대를 옮겨 출발 창을 넓힘. python t152c_aim.py [save i]
import sys, json, math, copy, numpy as np, t152c_g as g, t152c_lv as E
o, l, S0 = json.load(open('t152c_c.json'))[0]; SOL = [144, 9, 7, 36, 6]
q, T = g.xy(l, SOL); st = np.hypot(*np.diff(T[:, :2], axis=0).T) < 1e-9; k = int(np.argmax(st))
print('hit frame', k, 'at', T[k, :2].round(1), 'still', int(st[k:k+60].sum()))
_, Tn = g.xy(g.rm(l, ('turret', 0)), SOL); h = math.degrees(math.atan2(Tn[k, 3], Tn[k, 2])); Hp = T[k, :2]
out = []
for off in (0, 15, 30, 45, 60, 90):
    for sd in (-1, 1):
        for d in (120, 170, 220, 270):
            a_ = h + 180 + sd*off; p = Hp + d*g.u(a_); l2 = copy.deepcopy(l); c = l2['turret'][0]
            if not g.inb(p, 25) or min(g.dist(p, x['p']) for x in l2['planets']) < 90: continue
            aim = math.degrees(math.atan2(Hp[1] - p[1], Hp[0] - p[0])); a = int(round((d - 18)*60/260)); ph = (a + 30 - k - SOL[0]) % g.PER
            c.update(p=g.rd(p), aim=round(aim, 2), reach=round(d + 60, 1), phase=round(ph/60, 4))
            for dp in (-2, -1, 0, 1, 2):
                l3 = copy.deepcopy(l2); l3['turret'][0]['phase'] = round(((ph + dp) % g.PER)/60, 4)
                if g.go(l3, [[x] for x in SOL])['res'][0] != 1: continue
                s, m = E.ev(l3); out.append((round(s, 4), m, off*sd, d, dp, l3))
out.sort(key=lambda x: -x[0]); [print(x[:5]) for x in out[:8]]
if 'save' in sys.argv: json.dump([[o, out[int(sys.argv[-1])][5], S0]], open('t152c_c.json', 'w')); print('saved')
