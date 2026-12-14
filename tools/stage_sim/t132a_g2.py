import numpy as np, sim33, t132a_lay as T
N1s = list(range(0, 20)); A1s = [0, 40, 80]
P = []
for a in A1s:
    b = sim33.run(T.lay(), [a]*len(N1s), [a + n for n in N1s], maxf=1000)['board_f']
    for n1, bf in zip(N1s, b):
        st = bf + 40 if bf >= 0 else 400
        for n2 in range(0, 72, 2): P.append((a, n1, st, n2))
P = np.array(P)
out = []
for gx in range(300, 1000, 16):
    for gy in range(200, 740, 16):
        if np.hypot(gx - T.ICE[0], gy - T.ICE[1]) < 95 or np.hypot(gx - T.FIRE[0], gy - T.FIRE[1]) < 150: continue
        if gx < 720 and abs(gy - 405) < 75: continue
        r = sim33.run(T.lay(G=(gx, gy)), P[:, 0], P[:, 0] + P[:, 1], A2=P[:, 2], B2=P[:, 2] + P[:, 3], maxf=1500)
        W = r['res'] == 1
        if W.sum() < 30 or W[P[:, 3] == 0].any(): continue
        lo = []; hi = []
        for n1 in N1s:
            ws = P[W & (P[:, 1] == n1), 3]
            if len(ws): lo.append(ws.min()); hi.append(ws.max())
        if len(lo) < 5 or max(hi) >= 66: continue
        out.append((int(min(lo)), int(np.median(lo)), int(np.median(hi)), len(lo), int(W.sum()), gx, gy))
out.sort(key=lambda t: -(t[0] >= 8) * 1000 - t[4])
for o in out[:20]: print(o)
