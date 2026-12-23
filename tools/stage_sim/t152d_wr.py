# T152d 틀린 요소(● 오렌지 바람 띠 · ◆ 오렌지 웜홀) 자리(t147d_fin wr 틀): 답(자기장 행성) 자리 곁, 본 맵 2(답 없음 + 그 요소)에서 밀기 하나 격자 + 밀기 둘 표본 WIN 0.
# python t152d_wr.py <in.json> <secs> → t152d_wr.json
import sys, json, math, time, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; r = np.random.default_rng(1); t0 = time.time(); got = {0: [], 1: []}; R = l['planets'][2]['p']
OB = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [l['G'], l['O_'], l['ship']]; clr = lambda p, d: all(math.dist(p, q) > d for q in OB if q is not R)
T = int(round(l['fuel']*60)); a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, 6), np.arange(2, T + 1, 4))]; X1 = g.fl_((np.arange(0, g.PER, 4), a, n, a*0, a*0)); X2 = g.samples(l, S, 9600)
B1 = g.go(l, X1, 0)['res'] == 1; B2 = g.res(l, X2, 0) == 1   # 답 없이 바늘(우회로 표, 전부 1~2f)은 바탕으로 빼고 새 승리만 셈
def bad(l2): return ((g.go(l2, X1, 0)['res'] == 1) & ~B1).any() or ((g.res(l2, X2, 0) == 1) & ~B2).any()
while time.time() - t0 < float(sys.argv[2]) and min(len(got[0]), len(got[1])) < 5:
    k = 0 if len(got[0]) <= len(got[1]) else 1; an, d = r.uniform(0, 6.283), r.uniform(75, 230); p = (round(R[0] + d*math.cos(an), 1), round(R[1] + d*math.sin(an), 1))
    if not (70 < p[0] < 1530 and 70 < p[1] < 690) or not clr(p, 95): continue
    if k == 0: e = dict(p=p, size=(round(r.uniform(130, 170), 1), round(r.uniform(60, 80), 1)), ang=round(r.uniform(-180, 180), 1))
    else:
        q = (round(r.uniform(650, 1530), 1), round(r.uniform(70, 690), 1))
        if not clr(q, 100) or math.dist(p, q) < 250: continue
        e = [dict(p=p, partner=1, off=(0, 0)), dict(p=q, partner=0, off=(0, 0))]
    l2 = dict(l, **{'wind' if k == 0 else 'worm': [e] if k == 0 else e})
    if bad(l2): continue
    got[k].append((round(d), e)); print(k, round(d), json.dumps(e), round(time.time() - t0), flush=True)
json.dump(got, open('t152d_wr.json', 'w')); print('got', len(got[0]), len(got[1]))
