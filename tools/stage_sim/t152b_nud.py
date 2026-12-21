# T152b Goal 몇 px 옮기기: 창·밀기 2 없이 이긴 비율·밀기 1 없이 이긴 비율·한 번 꾹. python t152b_nud.py <반경> <걸음> [save]
import sys, json, copy, time, numpy as np, t152b_g as g
o, l, S = json.load(open('t152b_c.json'))[0]; R, st = int(sys.argv[1]), int(sys.argv[2]); r = np.random.default_rng(5); m = 1500; T = int(round(l['fuel']*60)); I = lambda a, b: r.integers(a, b, m)
X = [np.arange(0, g.PER, 8), I(0, 180), I(3, T + 1), I(0, 340), I(3, T + 1)]; a = np.arange(0, 300, 3); Hd = [X[0], a, a*0 + 2*T, a*0, a*0]
def ev(l2):
    w = g.res(l2, X) == 1; n = max(1, w.sum()); return float(w.any(1).mean()), int(w.sum()), float((g.res(l2, g.z(X, 4)) == 1).sum()/n), float((g.res(l2, g.z(X, 2)) == 1).sum()/n), float((g.res(l2, Hd) == 1).any(1).mean())
out = []; t0 = time.time()
for dx in range(-R, R + 1, st):
    for dy in range(-R, R + 1, st):
        l2 = copy.deepcopy(l); l2['G'] = (l['G'][0] + dx, l['G'][1] + dy)
        if not g.ok(l2): continue
        e = ev(l2); out.append((round(e[2] + e[3] + 2*e[4] + 3*max(0, e[0] - .27), 3), (dx, dy)) + tuple(round(x, 3) for x in e))
out.sort(); print('evals', len(out), round(time.time() - t0)); [print(x) for x in out[:10]]; print('now', [x for x in out if x[1] == (0, 0)])
if 'save' in sys.argv:
    dx, dy = out[0][1]; l['G'] = (l['G'][0] + dx, l['G'][1] + dy); json.dump([[o, l, S]], open('t152b_c.json', 'w')); print('saved G', l['G'])
