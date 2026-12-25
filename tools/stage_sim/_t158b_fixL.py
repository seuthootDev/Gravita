# T158b 둘째 바퀴: 행성 L + 역중력건을 층 2 아래 갈래 길 곁에 다시 놓고 블랙홀 B를 다시 맞춤 -> score. python _t158b_fixL.py <in.json> <seed> <secs> -> t158b_f_<seed>.json
import sys, json, time, copy, numpy as np
from t158b_opt import *
C = json.load(open(sys.argv[1])); seed = int(sys.argv[2]); secs = float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); out = []
o0, l0, _ = C[0]; print('base', round(o0['s'], 4))
while time.time() - t0 < secs:
    l = copy.deepcopy(l0); l.pop('HB'); kg = l['_i']['kg']
    qs = sweep(pl(l), 2, 600, trace=True); tr = qs['tr']; gy = l['geo'][0]['p'][1]; j = min(len(tr) - 1, kg + 110)
    dn = np.nonzero(alive_to(qs, j) & (V_(tr[j][1]) > gy + 50))[0]
    if len(dn) < 5: print('no down'); break
    i0 = int(r.choice(dn)); T = V_([(a[0][i0], a[1][i0], a[2][i0], a[3][i0]) for a in tr]); e = len(T) if qs['res'][i0] == 0 else int(qs['fr'][i0])
    ks = [k for k in range(kg + 30, min(e - 2, kg + 260)) if inb(T[k], 110)]
    if not ks: continue
    k = int(r.choice(ks)); R = M.PLANET[2][0]; p, h = side(T, k, r.choice([-1, 1])*r.uniform(R + 40, R + 140))
    others = [q['p'] for i, q in enumerate(l['planets']) if i != PL] + [l['EA']['planets'][0]['p']] + [w['p'] for w in l['EB']['worm']] + [l['G'], l['HA']]
    if not inb(p, R + 25) or min(dist(p, q) for q in others) < 170: continue
    l['planets'][PL] = dict(p=rd(p), cls=2)
    g = V_(p) + r.uniform(140, 260)*u(r.uniform(0, 360))
    if not inb(g, 30) or dist(g, l['ship']) < 120: continue
    l['turret'][0].update(p=rd(g), aim=round(math.degrees(math.atan2(p[1] - g[1], p[0] - g[0])), 2), reach=round(dist(g, p) - 66, 1), phase=round(float(r.uniform(0, 4)), 3))
    q2, up2, dn2 = branch(pl(l), 2)
    if dn2.sum() < 8: continue
    x = hole(r, pl(l), 2, 'HB', dn2, lambda p_: dist(p_, l['HA']) > 300 and dist(p_, l['ship']) > 250 and dist(p_, l['G']) > 120, ntry=40)
    if not x: continue
    l['HB'] = x[0]['HB']
    if not ok(l): continue
    o = score(l); print(round(o['s'], 4), {kk: o.get(kk) for kk in KEYS}, flush=True); out.append([o, l, []])
out.sort(key=lambda c: -c[0]['s']); json.dump(out[:6], open(f't158b_f_{seed}.json', 'w')); print('n', len(out))
