# T156e 혜성 흐름 다시 놓기: x·기울기·방향·위상을 무작위로, L 창 .15~.22를 지키며 혜성(꼬리 끔·뺌) 바꿈을 키움. python t156e_csfit.py <in.json> <secs> → OUT
import sys, json, time, math, copy, os, numpy as np, t156e_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; secs = float(sys.argv[2]); r = np.random.default_rng(int(os.environ.get('SEED', 1))); t0 = time.time()
X = g.samples(l, S, 4800, 7, 40); q, T = g.xy(l, S); a2 = S[1] + S[2] + S[3]; best = None; n = 0
def val(l2):
    w = g.W2(l2, X); m = int(w.sum()); Lw = w.any(1).mean()
    if m < 30 or not .15 <= Lw <= .22: return 0, Lw, m, 0
    w3 = g.W2(g.var(l2, 'cs-'), X); c = float((w3 & ~w).sum() + (w & ~w3).sum())/m
    if c > .3 and (g.W2(g.var(l2, 'spr-'), X).sum() > .05*m or g.W2(l2, g.z(X, 4)).sum() > .05*m): return 0, Lw, m, -c
    return min(c, 1.5)*(m/100)**.3, Lw, m, c
while time.time() - t0 < secs:
    k = int(r.integers(max(5, a2 - 60), min(len(T) - 2, a2 + 80))); l2 = copy.deepcopy(l); l2['cs'] = dict(x=round(float(T[k, 0] + r.uniform(-40, 40)), 1), tilt=round(r.uniform(-25, 25), 1), up=int(r.choice([-1, 1])), ph=round(r.uniform(0, 12), 2))
    v, Lw, m, c = val(l2); n += 1
    if best is None or v > best[0]: best = (v, l2); print(round(time.time() - t0), n, round(v, 3), round(Lw, 3), m, round(c, 2), l2['cs'], flush=True)
l2 = best[1]; o2 = g.score(l2, S); print({k_: o2.get(k_) for k_ in g.KEYS}); json.dump([(o2, l2, o2.get('sol', S))], open(os.environ.get('OUT', 't156e_cs.json'), 'w'))
