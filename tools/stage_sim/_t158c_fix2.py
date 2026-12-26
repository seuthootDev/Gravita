# T158c 층 1·2 통과본 고침: 허리케인 없이 층 2 이긴 칸(고운 격자) -> 0. 블랙홀 B·허리케인 공전(반지름·위상)·크기를 흔듦, 창 둘 15~22% 유지
import sys, json, copy, time, numpy as np, t158c_g as g
C = json.load(open(sys.argv[1])); l = C[int(sys.argv[2])]; r = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 0); t0 = time.time()
def sc(l):
    n0 = int(g.grid1(l, 2, elA=None).sum()); w1 = g.window(g.grid1(l, 1)); w2 = g.window(g.grid1(l, 2))
    pen = n0/100 + g.wd(w1)*10 + g.wd(w2)*10 + (1 if g.idle(l, 1) else 0) + (1 if (g.go(l, [g.L2, 0, 0], 2, 1400)['res'] == 17).any() else 0)
    return pen, n0, w1, w2
best = (sc(l), l); print('start', best[0], flush=True)
while time.time() - t0 < 250 and best[0][0] > 0:
    l2 = copy.deepcopy(best[1]); k = r.integers(3)
    if k == 0: l2['HB'] = g.rd((l2['HB'][0] + r.uniform(-30, 30), l2['HB'][1] + r.uniform(-30, 30)))
    elif k == 1: o = list(l2['HU']['orbit']); o[2] = round(o[2] + r.uniform(-15, 15), 1); o[4] = round((o[4] + r.uniform(-.3, .3)) % 6.283, 3); l2['HU'] = dict(l2['HU'], orbit=tuple(o))
    else: l2['HU'] = dict(l2['HU'], r=round(float(np.clip(l2['HU']['r'] + r.uniform(-6, 6), 28, 60)), 1))
    if not g.inb(l2['HB'], 70): continue
    s = sc(l2)
    if s[0] < best[0][0]: best = (s, l2); print('better', s, flush=True)
print('end', best[0]); json.dump([best[1]], open(sys.argv[1].replace('.json', f'_fix{sys.argv[2]}.json'), 'w'), indent=0)
