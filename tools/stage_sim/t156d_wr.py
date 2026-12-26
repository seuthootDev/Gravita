# T156d 틀린 요소(● 플라즈마 허리케인 · ◆ 거대 요정) 자리: 답(캐링턴) 자리 곁, 본 맵 2(답 없음 = 캐링턴·펄서 없음 + 그 요소)에서 밀기 하나 격자 WIN 0.
# python t156d_wr.py <in.json> <secs> → t156d_wr.json   (펄서는 답 ▲ 요소라 틀린 포인트엔 없음 — t156d_mv)
import sys, json, math, time, copy, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; r = np.random.default_rng(1); t0 = time.time(); got = {0: [], 1: []}; R = l['GE_']['p']
OB = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [g.dep_c(l['turret'][0]), l['G'], l['O_'], l['ship'], l['pulsar'][0]['p'], R]; clr = lambda p, d: all(math.dist(p, q) > d for q in OB)
T = g.tk(l); a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 4), np.arange(2, T + 1, 2))]; X1 = g.fl_((np.arange(0, g.PER, 4), a, n, a*0, a*0))
assert not (g.go(l, X1, 0)['res'] == 1).any()
def bad(l2): return int((g.go(l2, X1, 0)['res'] == 1).sum())
while time.time() - t0 < float(sys.argv[2]) and min(len(got[0]), len(got[1])) < 5:
    k = 0 if len(got[0]) <= len(got[1]) else 1; an, d = r.uniform(0, 6.283), r.uniform(150, 300); p = (round(R[0] + d*math.cos(an), 1), round(R[1] + d*math.sin(an), 1))
    if not (90 < p[0] < 1510 and 90 < p[1] < 666) or not clr(p, 130): continue
    l2 = copy.deepcopy(l)
    if k == 0: e = dict(p=p, r=int(r.uniform(35, 50)), strong=True, spin=int(r.choice([-1, 1]))); l2['storm'] = [e]
    else: e = dict(p=p, cls=int(r.integers(0, 2)), ab='sprite', fan=round(r.uniform(-180, 180), 1), strong=True); l2['planets'].append(e)
    b = bad(l2)
    if b: print(' bad', k, b, flush=True); continue
    got[k].append((round(d), e)); print(k, round(d), json.dumps(e), round(time.time() - t0), flush=True)
json.dump(got, open('t156d_wr.json', 'w')); print('got', len(got[0]), len(got[1]))
