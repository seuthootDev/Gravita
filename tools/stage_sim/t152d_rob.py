# T152d 셋째 바퀴: 조작 띠 언덕 오르기 — 본 맵 2에서 L 띠 ≥ 6(A 걸음 6·N 걸음 3 격자, L 걸음 1)인 칸 수를 늘림. 우회로(답 없이·본 맵 1 Goal)는 L 띠 ≥ 3 칸 0, 본 맵 1 코어 창 ≥ .22.
# python t152d_rob.py <in.json> <seed> <secs> <out.json>
import sys, json, time, copy, numpy as np, t152d_g as g
from t147d_join import rl
o, l, S = json.load(open(sys.argv[1]))[0]; r = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); Ls = np.arange(g.PER)
def grid(l_, mode, fu, st=1):
    A = np.arange(0, 151, 6); N = np.arange(2, int(round(fu*60)) + 1, 3); a, n = [x.ravel() for x in np.meshgrid(A, N, indexing='ij')]; L_ = Ls[::st]
    return g.go(l_, g.fl_((L_, a, n, a*0, a*0)), mode)['res'].reshape(len(L_), len(A), len(N))
def val(l_):
    w = grid(l_, 2, l_['fuel']) == 1; R = rl(w, 0, True); good = int((R >= 6).sum()); lf = float((R >= 6).any((1, 2)).mean())
    b0 = rl(grid(l_, 0, l_['fuel']) == 1, 0, True); r1 = grid(l_, 1, l_['tf'], 2); b1 = (r1 == 1).sum(); core = float((r1 == 17).any((1, 2)).mean())
    byp = int((b0 >= 3).sum()) + int(b1)
    idl = g.idle(l_, 2, 1) + g.idle(l_, 1, 1); byp += 30*idl
    return good + 40*lf - 5*byp - 50*max(0, .22 - core)*10, dict(good=good, lf=round(lf, 3), byp=byp, b0=int((b0 > 0).sum()), core=round(core, 3), idle=idl, win=round(float(w.any((1, 2)).mean()), 3))
v0, d0 = val(l); print('start', round(v0, 1), d0, round(time.time() - t0), flush=True); cur = (v0, l, d0)
while time.time() - t0 < float(sys.argv[3]):
    l2 = copy.deepcopy(cur[1]); N = r.normal; sc = r.choice([.3, 1, 2])
    for _ in range(r.integers(1, 3)):
        k = int(r.integers(0, 10))
        if k < 3: t = l2['turret'][k]; t['phase'] = round((t['phase'] + N(0, .08*sc)) % (t['period']/60), 4)
        elif k == 3: t = l2['turret'][1]; t['aim'] = round(t['aim'] + N(0, 3*sc), 2); t['reach'] = round(t['reach'] + N(0, 6*sc), 1)
        elif k == 4: t = l2['turret'][2]; t['p'] = g.rd(np.array(t['p']) + N(0, 8*sc, 2)); t['aim'] = round(t['aim'] + N(0, 3*sc), 2)
        elif k == 5: l2['G'] = g.rd(np.array(l2['G']) + N(0, 10*sc, 2))
        elif k == 6: q = l2['planets'][1]; q['phase'] = round((q['phase'] + N(0, .08*sc)) % 3, 3)
        else: q = l2['planets'][(k - 7) % 3]; q['p'] = g.rd(np.array(q['p']) + N(0, 6*sc, 2))
    if not g.ok(l2): continue
    v, d = val(l2)
    if v > cur[0]: cur = (v, l2, d); print(round(time.time() - t0), round(v, 1), d, flush=True)
json.dump([[{'rob': cur[2]}, cur[1], S]], open(sys.argv[4], 'w')); print('done', cur[2])
