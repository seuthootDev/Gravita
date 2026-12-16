# T137d 후보의 제트 위상 훑기: python t137d_ph.py <key> '<c json>'  (key = j3|j4) → Lw만, 좋은 것 끝에 전체 검사
import sys, json, copy, numpy as np, sim34, t137d_g2 as G, t137d_g1 as G1
key = sys.argv[1]; c = json.loads(sys.argv[2]); res = []
for ph in np.arange(0, 4, 0.2):
    q = copy.deepcopy(c); q[key]['phase'] = float(ph)
    W, _ = G.grid(G.lay2(q), Ls=G.LS); win = W == 1
    res.append((float(win.any(1).mean()) if win.any() else 9, ph, int(win.sum())))
    print('ph %.1f Lw %.3f W %d' % (ph, res[-1][0], res[-1][2]), flush=True)
best = sorted(r for r in res if r[2] > 200)[:2]
for lw, ph, _ in best:
    q = copy.deepcopy(c); q[key]['phase'] = float(ph); print('FULL', ph, G.score(q), json.dumps(q), flush=True)
