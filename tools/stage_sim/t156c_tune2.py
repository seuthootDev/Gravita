# T156c: 축 하나(기믹 위상)를 훑어 그 기믹의 관여(강화 → 원본 이긴 칸 바뀜)를 올림 — 창 15~22%·이긴 칸 수 ≥ 0.7배 유지. 빠른 판(ev 안 부름).
# python t156c_tune2.py <in.json> <idx> <axis fm|bu|gn> <out.json>
import sys, json, time, copy, numpy as np, t156c_g as G
src, idx, ax, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]; t0 = time.time()
o, l, S = json.load(open(src))[idx]; X = G.X_(l)
a, i, vals = {'fm': ('planets', G.FM, [x/60 for x in range(0, 900, 12)]), 'bu': ('turret', G.BU, [x/60 for x in range(0, 240, 4)]), 'gn': ('turret', G.GN, [x/60 for x in range(0, 240, 4)])}[ax]
def met(l_):
    w, _ = G.Wn(l_, X); n = int(w.sum()); Lw = float(w.any(1).mean())
    if n < 10: return -1, n, Lw, 0
    c, _ = G.ch(G.orig(l_, (a, i)), X, w, n); return c, n, Lw, c
c0, n0, L0, _ = met(l); print('start', ax, round(c0, 3), n0, round(L0, 3), flush=True); R = []
for v in vals:
    l2 = copy.deepcopy(l); l2[a][i]['phase'] = round(v, 4); c, n, Lw, _ = met(l2)
    if n >= .7*n0 and .15 <= Lw <= .23: R.append((min(c, .6), -abs(Lw - .19), v, n, Lw, c))
R.sort(reverse=True); print([(round(r[5], 2), r[2], r[3], round(r[4], 3)) for r in R[:6]], round(time.time() - t0))
if R and R[0][5] > c0: l[a][i]['phase'] = round(R[0][2], 4)
s, m = G.ev(l); json.dump([(dict(m, s=s), l, S)], open(out, 'w')); print('ev', round(s, 4), m)
