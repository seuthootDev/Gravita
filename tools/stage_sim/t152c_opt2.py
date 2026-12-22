# T152c: t152c_q_*.json 풀을 t152c_lv.ev(범위 벌점)로 다듬음. python t152c_opt2.py <seed> <secs> <in.json ...> → t152c_q_o<seed>.json
import sys, json, time, numpy as np, t152c_g as g, t152c_lv as E
seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time()
pool = [(o, l, S) for f in sys.argv[3:] for o, l, S in json.load(open(f))][:6]; pool = [(E.ev(l)[0], l, S) for o, l, S in pool]; it = 0
while time.time() - t0 < secs:
    i = int(r.integers(len(pool))); s, l, S = pool[i]; l2 = g.mut(l, r, r.choice([.3, 1, 2])); it += 1
    if not g.ok(dict(l2, fuel=max(.3, l2['fuel']))) or not (.1 <= l2['fuel'] <= .2): continue
    s2, m = E.ev(l2)
    if s2 > s: pool[i] = (s2, l2, S); print(round(time.time() - t0), i, round(s2, 4), m, flush=True)
pool.sort(key=lambda x: -x[0]); json.dump([(dict(s=s), l, S) for s, l, S in pool], open(f't152c_q_o{seed}.json', 'w')); print('it', it, [round(p[0], 4) for p in pool])
