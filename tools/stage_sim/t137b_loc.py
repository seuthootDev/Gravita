# T137b 지역 탐색: python t137b_loc.py <in.json> <out.json> <secs> <seed> [st=6,8,3]  (GEN 기본 t137b_g)
import sys, os, json, copy, time, numpy as np
import importlib; S = importlib.import_module(os.environ.get("GEN", "t137b_g"))
l0 = json.load(open(sys.argv[1])); l0 = l0[int(os.environ.get('IDX', 0))][1] if isinstance(l0, list) else l0
secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4])); ST = tuple(int(x) for x in (sys.argv[5] if len(sys.argv) > 5 else '6,8,3').split(','))
def jit(p, s): return (float(p[0] + r.normal(0, s)), float(p[1] + r.normal(0, s)))
def mut(l):
    q = copy.deepcopy(l); k = r.integers(12)
    if k == 0: q['planets'][0]['p'] = jit(q['planets'][0]['p'], 20 if r.random() < .5 else 8)
    elif k == 1: q['planets'][1]['p'] = jit(q['planets'][1]['p'], 20 if r.random() < .5 else 8)
    elif k == 2: q['planets'][2]['p'] = jit(q['planets'][2]['p'], 15)
    elif k == 3: pu = q['pulsar'][0]; pu['p'] = jit(pu['p'], 15)
    elif k == 4: pu = q['pulsar'][0]; pu['phase'] = round(float((pu['phase'] + r.normal(0, .1)) % (pu['on'] + pu['off'])), 2)
    elif k == 5: pu = q['pulsar'][0]; key = 'on' if r.random() < .5 else 'off'; pu[key] = round(float(np.clip(pu[key] + r.normal(0, .08), .6, 1.8)), 2)
    elif k == 6: g = q['geo'][0]; g['p'] = jit(g['p'], 12); g['r'] = round(float(np.clip(g['r'] + r.normal(0, 8), 70, 160)), 1)
    elif k == 7: g = q['geo'][0]; g['flip'] = round(float(np.clip(g['flip'] + r.normal(0, .1), .8, 2.2)), 2); g['phase'] = round(float(g['phase'] + r.normal(0, .1)), 2)
    elif k == 8: i = int(r.integers(2)); q['worm'][i]['p'] = jit(q['worm'][i]['p'], 10)
    elif k == 9: q['G'] = jit(q['G'], 15)
    elif k == 10: q['fuel'] = round(float(np.clip(q['fuel'] + r.normal(0, .05), .3, .95)), 2)
    else: q['v0'] = (float(q['v0'][0] + r.normal(0, 4)), 0.0)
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
