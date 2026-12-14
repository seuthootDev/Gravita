import sys, numpy as np, t132b_rs4 as R4
dy = 250
c = {'ship': (100.0, 200+dy), 'v0': (150.0, 0.0), 'geo': {'p': (501.8, 254.7+dy), 'r': 80.2, 'flip': 1.09, 'phase': 0.0}, 'bh': (766.4, 389.4+dy), 'big': {'p': (1025.1, 173.8+dy), 'cls': 2}}
H, P, nL, nN = R4.grid(c); Hb, _, _, _ = R4.grid(c, bh=None); Hp, _, _, _ = R4.grid(c, big=None)
rows = []
for cy in range(5, 36):
    for cx in range(50, 70):
        w = H[cy, cx]; x, y = cx*20+10, cy*20+10
        if w.sum() < 10 or np.hypot(x-c['big']['p'][0], y-c['big']['p'][1]) < 110: continue
        Q = P[w]; g = {}
        for q in Q: g.setdefault((q[0], q[1], q[2]), []).append(q[3])
        wide = 0
        for v in g.values():
            v = sorted(v); run = mx = 1
            for a, b in zip(v, v[1:]): run = run + 1 if b - a == 2 else 1; mx = max(mx, run)
            wide += mx*2 >= 6
        lf = len(set(Q[:, 0])) / nL; hold = int((Q[:, 3] >= 66).sum()); z = int((Q[:, 3] == 0).sum())
        rows.append((wide, round(wide/len(g), 2), round(lf, 2), hold, z, round(Hb[cy, cx].sum()/w.sum(), 2), round(Hp[cy, cx].sum()/w.sum(), 2), x, y))
rows = [r for r in rows if r[3] == 0 and r[4] == 0]; rows.sort(key=lambda t: -t[0])
for r in rows[:25]: print(r)
