# T147i 박자 훑기: 혜성(자리·위상·방향)과 초거대 기둥 위상·방향만 바꿔 창·관여를 고른다. python t147i_time.py <in.json> <번호> <secs> <out.json>
import sys, json, time, copy, numpy as np, t147i_g as g
o, l0, S = json.load(open(sys.argv[1]))[int(sys.argv[2])]; r = np.random.default_rng(5); t0 = time.time(); X = g.samples(l0, S, 7200); R = []
def rw(l): w = g.res(l, X) == 1; return w
while time.time() - t0 < float(sys.argv[3]):
    l = copy.deepcopy(l0); q = l['planets'][0]; c = l['cs']; c['ph'] = round(r.uniform(0, 4), 2); c['x'] = round(c['x'] + r.uniform(-25, 45), 1); c['up'] = int(r.choice([-1, 1])); c['tilt'] = round(r.uniform(-14, 14), 1); q['phase'] = round(r.uniform(0, 4), 2)
    q['dir'] = round((q['dir'] + r.normal(0, 25)) % 360, 1); q['p'] = g.rd(np.array(q['p']) + r.normal(0, 25, 2)); q['cls'] = int(r.integers(0, 2))
    if not g.ok(l): continue
    w = rw(l); Lw = w.any(1).mean()
    if not .2 <= Lw <= .36: continue
    d = w.sum()/w.any(1).sum()/w.shape[1]; e = {}
    for nm, k in (('sj', 0), ('com', 'cs')): v = rw(g.off(l, k)); e[nm] = (float((w & ~v).sum()/w.sum() + .6*(v & ~w).sum()/w.sum()), float(v.any(1).mean()))
    R.append((min(.35, e['sj'][0])*min(.35, e['com'][0])*min(1, d/.03), round(float(Lw), 2), round(float(d), 3), e, l))
R.sort(key=lambda x: -x[0]); print(len(R)); [print([x if not isinstance(x, float) else round(x, 3) for x in v[:4]]) for v in R[:6]]
P = [(g.score(l, S), l, S) for *_, l in R[:8]]; P = [(o, l, o.get('sol', S)) for o, l, S in P]; P.sort(key=lambda o: -o[0]['s']); json.dump(P, open(sys.argv[4], 'w')); [print(p[0], p[2]) for p in P[:3]]
