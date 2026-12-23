# T152d 넓은 확인: python t152d_fin.py <in.json> [i] — 본 맵 2 창(L 걸음 2 × A 0..150/3 × N 2..탱크/2) · 본 맵 1 코어 창·Goal 길 · 방치 · 끔 비교
import sys, json, copy, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2]) if len(sys.argv) > 2 else 0]
g.CH = [c for c in g.CH if c[1][0] != 'turret' or c[1][1] < len(l['turret'])]  # T152d 셋째 바퀴: 극저온 하나(c3)면 cr2 없음
def grid(l, mode, fuel, Ls=np.arange(0, g.PER, 2), A=np.arange(0, 151, 3), st=2):
    a, n = [x.ravel() for x in np.meshgrid(A, np.arange(2, int(round(fuel*60)) + 1, st), indexing='ij')]
    q = g.go(l, g.fl_((Ls, a, n, a*0, a*0)), mode); return q['res'].reshape(len(Ls), -1)
r2 = grid(l, 2, l['fuel']); w = r2 == 1; print('map2 window %.3f wins %d' % (w.any(1).mean(), w.sum()), 'L runs', ''.join('#' if x else '.' for x in w.any(1)[::4]))
r0 = grid(l, 0, l['fuel']); print('no-answer goal', (r0 == 1).sum()); r1 = grid(l, 1, l['tf']); print('map1 core window %.3f cells %d goal %d' % ((r1 == 17).any(1).mean(), (r1 == 17).sum(), (r1 == 1).sum()))
print('idle2', g.idle(l, 2, 1), 'idle1', g.idle(l, 1, 1))
for nm, k in g.CH:
    w2 = grid(g.off(l, k), 2, l['fuel']) == 1; print(nm, 'lost %.2f new %.2f win %.3f' % ((w & ~w2).sum()/w.sum(), (w2 & ~w).sum()/w.sum(), w2.any(1).mean()))
gl = copy.deepcopy(l); gl['turret'][1]['item'] = 'ability_off'; c0 = grid(gl, 1, l['tf']) == 17; c = r1 == 17; print('gun off map1 core lost %.2f new %.2f' % ((c & ~c0).sum()/c.sum(), (c0 & ~c).sum()/max(1, c.sum())))
