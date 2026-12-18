# T142b 국소 탐색: 자리·위상·상한·연료를 조금씩 흔들어 견고성(가장 좁은 띠) 올리기. python t142b_loc.py <in.json> <seed> <secs> [scale]
import sys, json, copy, time, numpy as np, t142b_rob as R, t142b_g as S
l0 = json.load(open(sys.argv[1])); seed = int(sys.argv[2]); secs = float(sys.argv[3]); sc = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
r = np.random.default_rng(seed); t0 = time.time(); ST = (12, 8, 4, 16, 4)
def obj(l):
    if S.idle_any(l, 6): return -1, None
    rb = R.robust_best(l, 60, st=ST)
    if not rb: return -1, None
    return min(rb['rb'], 8)*100 + sum(rb['bands']) + (int(__import__("os").environ.get("DSB", 60)) if rb["dS"] < 174 else 0), rb
def mut(l):
    q = copy.deepcopy(l); k = r.integers(0, 9); d = lambda s: float(r.normal(0, s*sc))
    if k == 0: q['bh'] = [(round(q['bh'][0][0] + d(25), 1), round(q['bh'][0][1] + d(25), 1))]
    elif k == 1: p = q['smbh'][0]['p']; q['smbh'][0]['p'] = (round(p[0] + d(20), 1), round(p[1] + d(20), 1))
    elif k == 2: q['smbh'][0]['phase'] = round((q['smbh'][0]['phase'] + d(8)) % 180, 1)
    elif k == 3: p = q['refl'][0]['p']; q['refl'][0]['p'] = (round(p[0] + d(20), 1), round(p[1] + d(20), 1)); q['refl'][0]['ang'] = round(q['refl'][0]['ang'] + d(0.08), 3); q['refl'][0]['len'] = round(min(240, max(80, q['refl'][0]['len'] + d(20))), 1)
    elif k == 4: j = int(r.integers(0, 2)); p = q['worm'][j]['p']; q['worm'][j]['p'] = (round(p[0] + d(20), 1), round(p[1] + d(20), 1))
    elif k == 5: p = q['planets'][0]['p']; q['planets'][0]['p'] = (round(p[0] + d(25), 1), round(p[1] + d(25), 1))
    elif k == 6: q['G'] = (round(q['G'][0] + d(25), 1), round(q['G'][1] + d(25), 1))
    elif k == 7: q['vmax'] = float(min(700, max(420, round(q['vmax'] + d(30)))))
    else: q['fuel'] = round(min(1.2, max(0.4, q['fuel'] + d(0.06))), 2)
    return q
cur = l0; cs, crb = obj(cur); print('start', cs, crb, flush=True)
while time.time() - t0 < secs:
    q = mut(cur)
    if not all(S.inside(p, 40) for p in [q['G'], q['planets'][0]['p'], q['refl'][0]['p']] + [w['p'] for w in q['worm']]): continue
    s, rb = obj(q)
    if s >= cs:
        if s > cs: print(round(time.time() - t0), s, rb, flush=True)
        cur, cs, crb = q, s, rb; json.dump(dict(cur, _rb=crb), open(f't142b_loc_{seed}.json', 'w'), default=float)
print('end', cs, crb)
