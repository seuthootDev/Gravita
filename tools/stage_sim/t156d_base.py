# T156d 바탕 모으기: st_bl → st_pu → st_ge → st_dp → st_mp → st_O 통과한 바탕(용암·Goal 전) → _t156d_base_<seed>.json. python t156d_base.py <seed> <secs>
import sys, json, time, copy, numpy as np, t156d_g as g
seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); out = []
while time.time() - t0 < secs:
    l, S = g.st0(r)
    if not g.st_bl(r, l, S) or not any(g.st_pu(r, l, S) for _ in range(3)): continue
    kg = g.st_ge(r, l, S)
    if kg is None: continue
    kd = g.st_dp(r, l, S, kg)
    if kd is None: continue
    km = g.st_mp(r, l, S, kd)
    if km is None or not any(g.st_O(r, l, S) for _ in range(3)): continue
    s2 = g.surv(l, S, 2, km + 150); s0 = g.surv(l, S, 0, km + 150); sw = g.surv(g.worig(l), S, 2, km + 150)
    out.append(dict(l=l, S=S, k=[kg, kd, km], sv=[s2, s0, sw])); print(len(out), [round(x, 3) for x in (s2, s0, sw)], flush=True)
json.dump(out, open(f'_t156d_base_{seed}.json', 'w'))
