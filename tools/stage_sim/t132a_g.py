import numpy as np, sim33, t132a_lay as T
N1s = list(range(3, 13)); A1 = 30
ex = sim33.run(T.lay(), [A1]*len(N1s), [A1 + n for n in N1s], maxf=1000)['exit_f']
P = np.array([(n1, e, n2) for n1, e in zip(N1s, ex) for n2 in range(0, 72)])
out = []
for gx in range(430, 680, 12):
    for gy in range(380, 600, 12):
        if np.hypot(gx - T.ICE[0], gy - T.ICE[1]) < 95: continue
        r = sim33.run(T.lay(G=(gx, gy)), np.full(len(P), A1), A1 + P[:, 0], A2=P[:, 1], B2=P[:, 1] + P[:, 2], maxf=1400)
        W = r['res'] == 1
        if W.sum() < 50: continue
        lo = []; hi = []; ok = 0
        for n1 in N1s:
            ws = P[W & (P[:, 0] == n1), 2]
            if len(ws): lo.append(ws.min()); hi.append(ws.max()); ok += 1
        if ok < 7 or max(hi) >= 70 - 12: continue
        out.append((min(lo), int(np.median(lo)), int(np.median(hi)), ok, int(W.sum()), gx, gy))
out.sort(key=lambda t: -t[0])
for o in out[:20]: print(o)
