import sys, numpy as np, sim33, t132b_lay as T, t132b_tab as TB
l = T.lay(G=T.G)
P, res, used, got = TB.grid(l, range(0, 3120, 13), N1s=range(0, 25, 2), D2s=range(80, 241, 20), N2s=range(0, 75, 1))
W = res == 1; g = {}
for i in np.where(W)[0]: g.setdefault(tuple(P[i, :3]), []).append((P[i, 3], used[i]))
rows = []
for k, v in g.items():
    n2 = sorted(x[0] for x in v); um = max(x[1] for x in v)
    run = mx = 1; st = best = n2[0]
    for a, b in zip(n2, n2[1:]):
        if b - a == 1: run += 1
        else: run = 1; st = b
        if run > mx: mx = run; best = st
    rows.append((mx, k, best, best+mx-1, round(um, 2)))
rows.sort(key=lambda t: -t[0])
for r in rows[:25]: print(r)
print('groups', len(rows), 'width>=6', sum(r[0] >= 6 for r in rows), 'width>=10', sum(r[0] >= 10 for r in rows))
