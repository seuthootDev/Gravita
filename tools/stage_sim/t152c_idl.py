# T152c 세 번째: 아이템 하나 방치 WIN 없애기 — 다른 수치는 지키는 작은 변형만. python t152c_idl.py <in.json> <seed> <secs> <out.json>
import sys, json, time, copy, numpy as np, t152c_g4 as G, t152c_g as g
o, l, S = json.load(open(sys.argv[1]))[0]; r = np.random.default_rng(int(sys.argv[2])); t0 = time.time()
its = [(('planets', i), it) for i in range(4) for it in ('gravity_down', 'gravity_off', 'gravity_up', 'gravity_invert', 'ability_off') if i or it == 'ability_off'] + [(('turret', i), 'ability_off') for i in range(3)]
def idl(l): return {str(k) + it: z for k, it in its for z in [g.idle(g.off(l, k, it), 2)] if z}
def okm(m): return min(m['bd'][:4] + [m['bd'][4] + 4]) >= 7 and .15 <= m['Lw'] <= .3 and m['np2'] <= .05 and m['nrf'] <= .15 and m['np1'] <= .15 and m['hold'] <= .22 and m['lv'] >= .3 and m['og'] >= .3
d0 = idl(l); best = (sum(d0.values()), l); print('start', d0, G.ev(l)[1], flush=True)
while time.time() - t0 < float(sys.argv[3]) and best[0] > 0:
    l2 = copy.deepcopy(best[1]); k = r.integers(4)
    if k == 0: l2['G'] = g.rd(np.array(l2['G']) + r.normal(0, 8, 2))
    elif k == 1: p = l2['planets'][1]; p['p'] = g.rd(np.array(p['p']) + r.normal(0, 8, 2)); p['fan'] = round((p['fan'] + r.normal(0, 6)) % 360, 1)
    elif k == 2: l2['v0'] = g.rd(np.array(l2['v0']) + r.normal(0, 3, 2))
    else: p = l2['planets'][int(r.integers(4))]; p['p'] = g.rd(np.array(p['p']) + r.normal(0, 6, 2))
    if not g.ok(dict(l2, fuel=.3)): continue
    d = idl(l2); z = sum(d.values())
    if z >= best[0]: continue
    e = G.ev(l2)
    if e[0] > 0 and okm(e[1]): best = (z, l2); print(round(time.time() - t0), z, d, e[1], flush=True)
json.dump([[{}, best[1], S]], open(sys.argv[4], 'w')); print('end', best[0])
