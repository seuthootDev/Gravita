# T152c 세 번째: 깔때기 배치(t152c_d_o*.json)에 둘째 극저온 포대를 더함 — 무작위 후보를 ev4로 골라 저장. python t152c_add2.py <in.json> <idx> <seed> <secs> <out.json>
import sys, json, time, copy, numpy as np, t152c_g4 as G, t152c_g as g
from t152c_g import xy, go, near, inb, dist, V_, PER
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]; r = np.random.default_rng(int(sys.argv[3])); t0 = time.time()
q, T = xy(l, S); sp = l['planets'][g.SG]['p']; lp = l['planets'][g.LV]['p']; dd = np.hypot(*(T[:, :2] - V_(sp)).T); ex = int(np.nonzero(dd < 200)[0].max()); e = near(T, V_(lp))
ks = [k for k in range(ex - 10, e - 10) if inb(T[k], 100)]; print('ks', len(ks), flush=True); best = (-1, None, None)
Ls = np.arange(0, PER, 3); P = [np.full(len(Ls), v) for v in S[1:]]
while time.time() - t0 < float(sys.argv[4]):
    t2 = G.mk_cr(r, T, int(r.choice(ks)))
    if not inb(t2['p'], 25) or min(dist(t2['p'], x['p']) for x in l['planets'] + l['turret']) < 90: continue
    l2 = copy.deepcopy(l); l2['turret'].insert(1, t2); qq = go(l2, [(Ls + S[0]) % PER] + P); hit = qq['frz_n'] > 0
    if hit[0] or not .65 <= hit.mean() <= .92: continue
    s, m = G.ev(l2)
    if s > best[0]: best = (s, l2, m); print(round(time.time() - t0), round(s, 4), round(float(hit.mean()), 2), m, flush=True)
if best[1]: json.dump([[dict(best[2], s=best[0]), best[1], S]], open(sys.argv[5], 'w')); print('saved')
