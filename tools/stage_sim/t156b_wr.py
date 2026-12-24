# T156b 틀린 요소(● 가속 반사판 · ▲ 자기꼬리 행성) 자리: 답(태양풍 띠) 자리 곁, 본 맵 2(답 없음 + 그 요소)에서 밀기 하나 격자 WIN 0.
# python t156b_wr.py <in.json> <secs> → t156b_wr.json
import sys, json, math, time, copy, numpy as np, t156b_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; r = np.random.default_rng(1); t0 = time.time(); got = {0: [], 1: []}; R = l['W_']['p']
OB = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [l['G'], l['O_'], l['ship'], l['sun'][0]['p']]; clr = lambda p, d: all(math.dist(p, q) > d for q in OB) and math.dist(p, l['sun'][0]['p']) > 230
T = g.tk(l); a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 4), np.arange(2, T + 1, 2))]; X1 = g.fl_((np.arange(0, g.PER, 4), a, n, a*0, a*0))
assert not (g.go(l, X1, 0)['res'] == 1).any()
def bad(l2): return (g.go(l2, X1, 0)['res'] == 1).any()
while time.time() - t0 < float(sys.argv[2]) and min(len(got[0]), len(got[1])) < 5:
    k = 0 if len(got[0]) <= len(got[1]) else 1; an, d = r.uniform(0, 6.283), r.uniform(60, 220); p = (round(R[0] + d*math.cos(an), 1), round(R[1] + d*math.sin(an), 1))
    if not (70 < p[0] < 1530 and 70 < p[1] < 690) or not clr(p, 110): continue
    l2 = copy.deepcopy(l)
    if k == 0: e = dict(p=p, ang=round(r.uniform(-math.pi, math.pi), 3), len=round(r.uniform(90, 130), 1), boost=True); l2['refl'] = [e]
    else: e = dict(p=p, cls=int(r.integers(0, 2)), ab='mag', strong=True, spin=int(r.choice([-1, 1])), tail=round(r.uniform(-180, 180), 1)); l2['planets'] = l2['planets'] + [e]
    if bad(l2): continue
    got[k].append((round(d), e)); print(k, round(d), json.dumps(e), round(time.time() - t0), flush=True)
json.dump(got, open('t156b_wr.json', 'w')); print('got', len(got[0]), len(got[1]))
