# T137e: 퍼즐 이긴 칸의 피날레 진입 상태(L, x, y, vx, vy) → _t137e_ent.npy.  python t137e_ent.py <layout json>
import sys, json, numpy as np, sim34, t137e_g as S
l = json.load(open(sys.argv[1]))[0][1]; st = (3, 4, 2); ax, o = S.lattice(l, st); W = o['res'] == 1
idx = np.argwhere(W); G = np.array(l['G']); out = []
for a, b, c in idx:
    L, A, N = int(ax[0][a]), int(ax[1][b]), int(ax[2][c])
    q = sim34.run(l, [L + A], [L + A + N], L=L, maxf=L + 1500, trace=True); xy = np.array([[t[0][0], t[1][0]] for t in q['tr']])
    k = int(np.argmax(np.hypot(*(xy - G).T) <= 60 + 1e-9)); v = (xy[k] - xy[k - 1])*60
    out.append((L + k, xy[k][0], xy[k][1], v[0], v[1], A, N, L))
out = np.array(out); np.save('_t137e_ent.npy', out); print(len(out), 'speed', np.percentile(np.hypot(out[:, 3], out[:, 4]), [0, 50, 100]).round(), 'pos', out[:, 1:3].min(0).round(), out[:, 1:3].max(0).round(), 'head', np.percentile(np.degrees(np.arctan2(out[:, 4], out[:, 3])), [0, 50, 100]).round())
