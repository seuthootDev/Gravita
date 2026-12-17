# T137e 별 자리 2: L 몇 개 × 고운 (A, N) 궤적 → 후보 자리마다 별 띠·기본 띠(robust 좌표: 시작만/끝만)의 최대 폭.
import json, numpy as np, sim34, t137e_g as S
l = json.load(open('t137e_final.json')); l.pop('star', None); G0 = np.array(l['fin']['p']); R = sim34.STAR_R - 2
AS = np.arange(95, 150); NS = np.arange(0, 41); a, n = np.meshgrid(AS, NS, indexing='ij'); a = a.ravel(); n = n.ravel()
xs = np.arange(560, 1240, 12); ys = np.arange(330, 720, 12); P = np.array([(x, y) for x in xs for y in ys], float)
objs = [np.array(p['p']) for p in l['planets']] + [np.array(r_['p']) for r_ in l['refl']] + [np.array(s_['p']) for s_ in l['sun']] + [G0]
P = np.array([p for p in P if min(np.hypot(*(p - o)) for o in objs) >= 80])
HIT = {}; WIN = set()
for L in (115, 130, 145, 160):
    q = sim34.run(l, L + a, L + a + n, L=L, maxf=L + 1500, trace=True)
    X = np.array([t[0] for t in q['tr']]); Y = np.array([t[1] for t in q['tr']]); res = np.asarray(q['res'])
    for e in np.where(res == 1)[0]:
        x, y = X[:, e], Y[:, e]; k = int(np.argmax(np.hypot(x - G0[0], y - G0[1]) < 60)); x, y = x[:k:2], y[:k:2]
        d = np.hypot(x[None, :] - P[:, 0:1], y[None, :] - P[:, 1:2]).min(1); c = (L, int(L + a[e]), int(L + a[e] + n[e])); WIN.add(c); HIT[c] = d < R
cells = sorted(WIN); H = np.array([HIT[c] for c in cells]); idx = {c: i for i, c in enumerate(cells)}
def best(mask, k):
    S_ = {c for c, m in zip(cells, mask) if m}; b = 0
    for c in S_:
        if k == 1: q = (c[0], c[1] + 1, c[2])
        else: q = (c[0], c[1], c[2] + 1)
        p_ = (c[0], c[1] - 1, c[2]) if k == 1 else (c[0], c[1], c[2] - 1)
        if p_ in S_: continue
        w = 1; cc = c
        while True:
            cc = (cc[0], cc[1] + 1, cc[2]) if k == 1 else (cc[0], cc[1], cc[2] + 1)
            if cc not in S_: break
            w += 1
        b = max(b, w)
    return b
out = []
for j in range(len(P)):
    m = H[:, j]; f = m.mean()
    if not (0.12 <= f <= 0.4): continue
    sa, sn, ba, bn = best(m, 1), best(m, 2), best(~m, 1), best(~m, 2); out.append((min(sa, sn, ba, bn), round(float(f), 3), tuple(P[j]), sa, sn, ba, bn))
out.sort(key=lambda o: -o[0])
for o in out[:12]: print(o)
