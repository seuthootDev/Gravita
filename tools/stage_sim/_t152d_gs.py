# T152d 셋째 바퀴: Goal 자리 훑기(넓은 격자) — 답 없이 Goal·본 맵 1 Goal·본 맵 2 창. python _t152d_gs.py <in.json> <x0> <x1> <y0> <y1> <step>
import sys, json, time, copy, numpy as np, t152d_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; x0, x1, y0, y1, st = map(float, sys.argv[2:7]); t0 = time.time()
Ls = np.arange(0, g.PER, 2)
def grid(l_, mode, fu, A=np.arange(0, 151, 3)):
    a, n = [x.ravel() for x in np.meshgrid(A, np.arange(2, int(round(fu*60)) + 1, 2), indexing='ij')]
    return g.go(l_, g.fl_((Ls, a, n, a*0, a*0)), mode)['res'].reshape(len(Ls), -1)
out = []
for gx in np.arange(x0, x1 + 1, st):
    for gy in np.arange(y0, y1 + 1, st):
        l2 = copy.deepcopy(l); l2['G'] = [float(gx), float(gy)]
        if not g.ok(l2): continue
        r0 = (grid(l2, 0, l2['fuel']) == 1).sum(); r1 = grid(l2, 1, l2['tf']); w = grid(l2, 2, l2['fuel']) == 1
        out.append((int(r0), int((r1 == 1).sum()), round(float(w.any(1).mean()), 3), int(w.sum()), gx, gy)); print(out[-1], round(time.time() - t0), flush=True)
out.sort(key=lambda x: (x[0] + x[1], -x[2])); print('best', out[:8])
