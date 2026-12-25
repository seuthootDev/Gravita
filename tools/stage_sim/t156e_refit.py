# T156e 포대 다시 놓기: 앞선 후보의 포대 하나(기본 극저온 CR)를 자리·조준·위상 무작위로 다시 놓아 L 창을 TGT(.18) 근처로 줄이면서 이긴 칸을 남김.
# python t156e_refit.py <in.json> <i> <secs> [turret idx] → t156e_rf.json (score 붙여 저장)
import sys, json, time, math, copy, os, numpy as np, t156e_g as g
src, i, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); ti = int(sys.argv[4]) if len(sys.argv) > 4 else g.CR; TGT = float(os.environ.get('TGT', .18))
o, l, S = json.load(open(src))[i]; r = np.random.default_rng(int(os.environ.get('SEED', 1))); t0 = time.time()
X = g.samples(l, S, 4800, 7, 40); w0 = g.W2(l, X); print('base n', int(w0.sum()), 'Lw', w0.any(1).mean(), flush=True)
q, T = g.xy(l, S); kind = l['turret'][ti]['kind']; best = None; n = 0
def val(w):
    Lw = w.any(1).mean(); m = w.sum(); return (m/max(1, w0.sum()))**.5*math.exp(-12*abs(Lw - TGT)) if Lw >= .12 else 0, Lw, int(m)
while time.time() - t0 < secs:
    k = int(r.integers(5, min(len(T) - 2, S[1] + 60))); h = g.hd(T, k); a_ = h + r.choice([-1, 1])*r.uniform(40, 140); d = r.uniform(140, 260); p = T[k, :2] + d*g.u(a_)
    l2 = copy.deepcopy(l); tu = l2['turret'][ti]; tu.update(p=g.rd(p), aim=round(a_ + 180, 2), reach=round(d + r.uniform(30, 110), 1))
    if not g.inb(p, 30) or min([g.dist(p, x) for j, x in enumerate(g.pts(l2)) if x is not tu['p']] + [999]) < 90 or g.dist(p, l2['ship']) < 100: continue
    for ph in r.permutation(np.arange(0, 4, .1))[:8]:
        tu['phase'] = round(float(ph), 3); v, Lw, m = val(g.W2(l2, X)); n += 1
        if best is None or v > best[0]: best = (v, Lw, m, copy.deepcopy(l2)); print(round(time.time() - t0), n, round(v, 3), round(Lw, 3), m, tu['p'], tu['phase'], flush=True)
l2 = best[3]; o2 = g.score(l2, S); print({k_: o2.get(k_) for k_ in g.KEYS}); json.dump([(o2, l2, o2.get('sol', S))], open(os.environ.get('OUT', 't156e_rf.json'), 'w'))
