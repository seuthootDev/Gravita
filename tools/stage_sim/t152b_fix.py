# T152b 아이템 방치 WIN 없애기: 소행성 흐름 위상·x를 조금 바꿔 L 강화 방치 WIN 0 + 창·빼기 그대로인 것. python t152b_fix.py [save]
import sys, json, copy, numpy as np, t152b_g as g
o, l, S = json.load(open('t152b_c.json'))[0]; r = np.random.default_rng(5); m = 1500; T = int(round(l['fuel']*60)); I = lambda a, b: r.integers(a, b, m)
X = [np.arange(0, g.PER, 8), I(0, 180), I(3, T + 1), I(0, 340), I(3, T + 1)]
up = (g.go(g.off(l, ('planets', 0), 'gravity_up'), (np.arange(0, g.PER), 0, 0, 0, 0), 1400)['res'] == 1); print('idle-win L', np.nonzero(up)[0])
out = []; R = np.random.default_rng(int(sys.argv[1])); a = np.arange(0, 300, 3); Hd = [X[0], a, a*0 + 2*T, a*0, a*0]
for i in range(int(sys.argv[2])):
    l2 = g.mut(l, R, .3)
    if not g.ok(l2): continue
    bad = sum(g.idle(g.off(l2, k, it), 1) for k in (('planets', 0), ('planets', 1)) for it in ('gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert')) + g.idle(l2)
    if bad: continue
    w = g.res(l2, X) == 1; n = max(1, w.sum()); out.append((round(float(w.any(1).mean()), 3), int(w.sum()), round(float((g.res(l2, g.z(X, 4)) == 1).sum()/n), 3), round(float((g.res(l2, g.z(X, 2)) == 1).sum()/n), 3), round(float((g.res(l2, Hd) == 1).any(1).mean()), 3), l2))
out.sort(key=lambda x: x[2] + x[3] + 2*x[4] - x[1]/5000); [print(x[:5]) for x in out[:8]]
if 'save' in sys.argv and out:
    l = out[0][5]; json.dump([[o, l, S]], open('t152b_c.json', 'w')); print('saved', json.dumps(l))
