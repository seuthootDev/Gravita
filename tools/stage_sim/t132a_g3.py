import sys, numpy as np, sim33, t132a_lay as T
A1s = [0, 30, 60]; N1s = [3, 5, 8, 10, 12]
P = []
for a in A1s:
    b = sim33.run(T.lay(), [a]*len(N1s), [a + n for n in N1s], maxf=1000)['board_f']
    for n1, bf in zip(N1s, b):
        for n2 in range(0, 73): P.append((a, n1, bf + 40, n2))
P = np.array(P)
out = []
for gx in range(300, 1300, 16):
    for gy in range(40, 740, 16):
        if np.hypot(gx - T.ICE[0], gy - T.ICE[1]) < 95 or np.hypot(gx - T.FIRE[0], gy - T.FIRE[1]) < 150: continue
        if gx < 720 and abs(gy - 405) < 75: continue
        if gx > 1000 and gy > 380: continue
        r = sim33.run(T.lay(G=(gx, gy)), P[:, 0], P[:, 0] + P[:, 1], A2=P[:, 2], B2=P[:, 2] + P[:, 3], maxf=1500)
        W = r['res'] == 1
        if W.sum() < 20 or W[P[:, 3] == 0].any(): continue
        wid = []; his = []
        for a in A1s:
            for n1 in N1s:
                ws = P[W & (P[:, 0] == a) & (P[:, 1] == n1), 3]
                wid.append(len(ws)); his.append(ws.max() if len(ws) else 0)
        if max(his) >= 70: continue
        out.append((int(min(wid)), int(np.median(wid)), int(W.sum()), gx, gy))
out.sort(key=lambda t: (-t[0], -t[1]))
SA = np.repeat(np.arange(0, 150, 3), 73); SN = np.tile(np.arange(0, 73), 50)
k = 0
for o in out:
    if o[0] < 6: break
    r = sim33.run(T.lay(G=(o[3], o[4])), SA, SA + SN, maxf=1600)
    sw = int((r['res'] == 1).sum())
    if sw == 0:
        print(o, 'single 0', flush=True); k += 1
        if k >= 12: break
