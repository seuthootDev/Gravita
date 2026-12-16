# T137c 지역 탐색: python t137c_loc.py <in.json> <out.json> <secs> <seed> [st=3,4,2]  (IDX = 후보 번호)
import sys, os, json, copy, time, numpy as np
import t137c_g as S
l0 = json.load(open(sys.argv[1])); l0 = l0[int(os.environ.get('IDX', 0))][1] if isinstance(l0, list) else l0
secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4])); ST = tuple(int(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '3,4,2').split(','))
def jit(p, s): return (round(float(p[0] + r.normal(0, s)), 1), round(float(p[1] + r.normal(0, s)), 1))
def mut(l):
    q = copy.deepcopy(l); k = r.integers(11)
    if k == 0: i = int(r.integers(len(q['planets']))); q['planets'][i]['p'] = jit(q['planets'][i]['p'], 15 if r.random() < .5 else 6)
    elif k == 1: i = int(r.integers(2)); q['refl'][i]['p'] = jit(q['refl'][i]['p'], 6)
    elif k == 2: i = int(r.integers(2)); q['refl'][i]['ang'] = float(q['refl'][i]['ang'] + r.normal(0, .04))
    elif k == 3: t = q['turret'][0]; t['phase'] = round(float((t['phase'] + r.normal(0, .15)) % 3.0), 2)
    elif k == 4: t = q['turret'][0]; t['p'] = jit(t['p'], 10); t['aim'] = round(float(t['aim'] + r.normal(0, 3)), 1)
    elif k == 5: fb = [p for p in q['planets'] if p.get('ab') == 'frb'][0]; fb['phase'] = round(float((fb['phase'] + r.normal(0, .15)) % 3.0), 2)
    elif k == 6: rl = q['rail'][0]['pts']; i = int(r.integers(len(rl))); rl[i] = jit(rl[i], 8)
    elif k == 7: q['G'] = jit(q['G'], 15)
    elif k == 8: q['fuel'] = round(float(np.clip(q['fuel'] + r.normal(0, .04), .3, .95)), 2)
    elif k == 9: q['v0'] = (round(float(q['v0'][0] + r.normal(0, 4)), 1), 0.0)
    else: sp = [p for p in q['planets'] if p.get('ab') == 'sprite'][0]; sp['fan'] = round(float(sp['fan'] + r.normal(0, 8)), 1)
    return q
def score(l):
    try: s = S.evals(l, ST)
    except AssertionError: return 0, None
    return (s['score'], s) if s else (0, None)
t0 = time.time(); best, bs = score(l0); print('start', round(best, 2), bs, 'sec', round(time.time() - t0, 1), flush=True); cur = l0; n = 0
while time.time() - t0 < secs:
    n += 1; q = mut(cur)
    if r.random() < .3: q = mut(q)
    v, s = score(q)
    if v > best: best, cur = v, q; print(n, round(v, 2), s, flush=True); json.dump(cur, open(sys.argv[2], 'w'), default=float)
print('n', n, 'best', best)
