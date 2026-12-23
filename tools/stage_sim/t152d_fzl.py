# T152d: 극저온 둘·위상·Goal 언덕 오르기 — 우회로(답 없이·본 맵 1 Goal, 중간 격자) 0으로, 이긴 칸·창 지킴. python t152d_fzl.py <in.json> 0 <seed> <secs> <out.json>
# T152d 두 번째 시도: 극저온 하나(turret j)를 우회로(답 없이 Goal·본 맵 1 Goal) 막기 자리로 — 133 t152c_fz5 방식.
# python t152d_fz.py <in.json> <j-unused> <seed> <secs> <out.json>
import sys, json, time, math, copy, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; j = int(sys.argv[2]); r = np.random.default_rng(int(sys.argv[3])); t0 = time.time()
Ls = np.arange(0, g.PER, int(__import__('os').environ.get('LST', 6)))
def hgrid(l_, mode, fu, Lx=Ls):
    a, n = [x.ravel() for x in np.meshgrid(np.arange(0, 151, int(__import__('os').environ.get('AST', 6))), np.arange(2, int(round(fu*60)) + 1, int(__import__('os').environ.get('NST', 3))))]
    return g.go(l_, g.fl_((Lx, a, n, a*0, a*0)), mode)['res'], a, n
X = g.samples(l, S, 4800)
def W(l_): return g.res(l_, X) == 1
def byp(l_):
    r0 = hgrid(l_, 0, l_['fuel'])[0]; r1 = hgrid(l_, 1, l_['tf'])[0].reshape(len(Ls), -1); byp.core = float((r1 == 17).any(1).mean()); return int((r0 == 1).sum() + (r1 == 1).sum())
w0 = W(l); n0 = w0.sum(); b0 = byp(l); print('wins', n0, 'win L', round(w0.any(1).mean(), 3), 'bypass', b0, round(time.time() - t0), flush=True)

cur = (b0, l); best_s = -b0
while time.time() - t0 < float(sys.argv[4]):
    l2 = copy.deepcopy(cur[1]); N = r.normal; sc = r.choice([.3, 1, 2])
    for _ in range(r.integers(1, 3)):
        k = int(r.integers(0, 9))
        if k < 2:
            t = l2['turret'][2 + k % (len(l2['turret']) - 2)]; t['p'] = g.rd(np.array(t['p']) + N(0, 8*sc, 2)); t['aim'] = round(t['aim'] + N(0, 3*sc), 2); t['reach'] = round(t['reach'] + N(0, 10*sc), 1)
        elif k < 4: t = l2['turret'][min(k, len(l2['turret']) - 1)]; t['phase'] = round((t['phase'] + N(0, .06*sc)) % 4, 4)
        elif k == 4: l2['G'] = g.rd(np.array(l2['G']) + N(0, 10*sc, 2))
        elif k == 5: l2['tf'] = round(float(l2['tf'] + N(0, .03*sc)), 2)
        elif k == 6: l2['O_'] = g.rd(np.array(l2['O_']) + N(0, 10*sc, 2))
        else: q = l2['planets'][k - 6]; q['p'] = g.rd(np.array(q['p']) + N(0, 6*sc, 2))
    if not g.ok(l2): continue
    w = W(l2); keep = (w & w0).sum()/n0; wl = w.any(1).mean()
    if keep < .75 or wl < .15: continue
    b = byp(l2)
    if byp.core < .22: continue
    s = -b + 3*min(keep, 1)
    if s >= best_s - .2:
        if b < cur[0]: print(round(time.time() - t0), 'byp', b, 'core', round(byp.core, 2), 'keep', round(keep, 2), 'wl', round(wl, 3), flush=True)
        best_s = max(s, best_s); cur = (b, l2)
json.dump([[{'byp': cur[0]}, cur[1], S]], open(sys.argv[5], 'w')); print('done', cur[0])
