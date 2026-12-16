# T137a 지역 탐색: python t137a_loc.py <in.json> <out.json> <secs> <seed> [st=6,8,3]
import sys, os, json, copy, time, numpy as np
import importlib; S = importlib.import_module(os.environ.get("GEN", "t137a_s"))
S.SOFT = bool(os.environ.get('SOFT'))
l0 = json.load(open(sys.argv[1])); l0 = l0[0][1] if isinstance(l0, list) else l0
secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4])); ST = tuple(int(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '6,8,3').split(','))
def jit(p, s): return (float(p[0] + r.normal(0, s)), float(p[1] + r.normal(0, s)))
def mut(l):
    q = copy.deepcopy(l); k = r.integers(10 if os.environ.get('MUTV') else 8)
    if k == 0: q['planets'][0]['p'] = jit(q['planets'][0]['p'], 25 if r.random() < .5 else 10)
    elif k == 1: q['planets'][1]['p'] = jit(q['planets'][1]['p'], 30 if r.random() < .5 else 10)
    elif k == 2: q['planets'][2]['p'] = jit(q['planets'][2]['p'], 15)
    elif k == 3: q['bh'][0] = jit(q['bh'][0], 15)
    elif k == 4:
        rf = q['refl'][0]; rf['p'] = jit(rf['p'], 10); rf['ang'] = round(float(rf['ang'] + r.normal(0, .08)), 3); rf['len'] = round(float(np.clip(rf['len'] + r.normal(0, 8), 80, 150)), 1)
    elif k == 5: q['G'] = jit(q['G'], 15)
    elif k == 6: q['fuel'] = round(float(np.clip(q['fuel'] + r.normal(0, .05), .25, .9)), 2)
    elif k == 8: q['v0'] = (float(q['v0'][0] + r.normal(0, 3)), 0.0)
    elif k == 9:
        y = float(q['ship'][1] + r.normal(0, 6)); q['ship'] = (90.0, y); q['turret'][0]['p'] = (40.0, y)
    else:
        t = q['turret'][0]; t['reach'] = round(float(np.clip(t['reach'] + r.normal(0, 25), 150, 900)), 1)
    return q
def score(l):
    s = S.evals(l, ST); return (s['score'], s) if s else (0, None)
t0 = time.time(); best, bs = score(l0); print('start', round(best, 2), bs, 'sec', round(time.time() - t0, 1), flush=True); cur = l0; n = 0
while time.time() - t0 < secs:
    n += 1; q = mut(cur)
    if r.random() < .3: q = mut(q)
    v, s = score(q)
    if v > best: best, cur = v, q; print(n, round(v, 2), s, flush=True); json.dump(cur, open(sys.argv[2], 'w'), default=float)
print('n', n, 'best', best)
