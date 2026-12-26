# T158c 둘째 바퀴 진단: 층 2가 선 후보(t158c_l2q_*.json)에 블랙홀 A 자리를 80px 격자로 훑어 층 1 창(아주 거친 격자) 분포
import sys, json, time, numpy as np, t158c_g as g
C = json.load(open(sys.argv[1])); LQ = np.arange(0, 3600, 32)
def qw(l):
    t = g.tk(l, 1); As = np.arange(0, 220, 16); Ns = np.arange(3, t + 1, 8)
    LL, AA, NN = [x.ravel() for x in np.meshgrid(LQ, As, Ns, indexing='ij')]
    return float((g.go(l, [LL, AA, NN], 1, 700)['res'] == 17).reshape(len(LQ), -1).any(1).mean())
for ci, l in enumerate(C):
    t0 = time.time(); res = []
    for x in range(80, 1560, 80):
        for y in range(80, 860, 80):
            p = (x, y)
            if g.dist(p, l['ship']) < 320 or any(g.dist(p, q['p']) < g.M.PLANET[q['cls']][0] + 80 for q in l['planets']): continue
            res.append((qw(dict(l, HA=p)), p))
    res.sort(key=lambda z: -z[0]); inr = [z for z in res if .12 <= z[0] <= .3]
    ok = [z for z in inr[:15] if not g.idle(dict(l, HA=z[1]), 1)]
    print(ci, 'w2', l.get('_w2'), 'top', [(round(a, 3), p) for a, p in res[:4]], 'in.12-.3', len(inr), 'idle0', [(round(a, 3), p) for a, p in ok[:5]], round(time.time() - t0), 's', flush=True)
