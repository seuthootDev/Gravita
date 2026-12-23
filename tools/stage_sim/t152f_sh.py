# T152f: 원본 봉인탄(turret 1)만 다시 놓아 창을 좁힘 — 출발 직선을 거슬러 쏘는 자리·위상을 훑고 창 0.18~0.27 중 ev 최고를 남김.
# python t152f_sh.py <in.json> <idx> <seed> <secs> <out.json>
import sys, json, time, copy, numpy as np, t152f_g as f
src, ix, seed, secs, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
r = np.random.default_rng(seed); o, l, S = json.load(open(src))[ix]; t0 = time.time()
X = f.X_(l); w, _ = f.Wn(l, X); V = f.g.wins(X, w); Sb = [int(x) for x in V[len(V)//2]]; q, T = f.xy(l, Sb)
print('base win', Sb, 'Lw', round(float(w.any(1).mean()), 3), flush=True)
ks = [k for k in range(8, min(len(T) - 2, Sb[1] + Sb[2] + 40)) if f.inb(T[k], 90)]; best = []
while time.time() - t0 < secs:
    l2 = copy.deepcopy(l); t1 = f.mk_sh(r, T, int(r.choice(ks)), (4, 40), (160, 420)); t1['phase'] = round(int(r.integers(0, f.PER))/60, 4)
    if not f.inb(t1['p'], 25) or f.dist(t1['p'], l['ship']) < 120 or min(f.dist(t1['p'], x['p']) for x in l['planets']) < 100 or f.dist(t1['p'], l['turret'][0]['p']) < 90: continue
    l2['turret'][1] = t1
    if not f.ok(l2): continue
    Lw = float(f.Wn(l2, X)[0].any(1).mean())
    if not .16 <= Lw <= .28: continue
    s, m = f.ev(l2); best.append((s, l2)); print(round(time.time() - t0), round(s, 4), m, flush=True)
best.sort(key=lambda x: -x[0]); json.dump([(dict(s=s), l2, S) for s, l2 in best[:6]], open(out, 'w')); print('n', len(best), [round(b[0], 4) for b in best[:6]])
