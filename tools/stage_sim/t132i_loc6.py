# T132i 지역 탐색(배치 6, 밀기 하나): python t132i_loc6.py <in.json> <out.json> <secs> <seed>
import sys, json, copy, time, numpy as np, t132i_s6 as S6
l0 = json.load(open(sys.argv[1])); l0 = l0[0][1] if isinstance(l0, list) else l0
secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]))
exec('def mut' + open('t132i_loc.py', encoding='utf-8').read().split('def mut')[1].split('best, bs')[0].replace('.3, .95', '.15, .6'))
def score(l):
    s = S6.evals(l); return (s['score'], s) if s else (0, None)
best, bs = score(l0); print('start', round(best, 2), bs, flush=True); cur = l0; t0 = time.time(); n = 0
while time.time() - t0 < secs:
    n += 1; q = mut(cur)
    if r.random() < .3: q = mut(q)
    if r.random() < .15: q['G'] = (q['G'][0] + r.normal(0, 15), q['G'][1] + r.normal(0, 15))
    v, s = score(q)
    if v > best: best, cur = v, q; print(n, round(v, 2), s, flush=True); json.dump(cur, open(sys.argv[2], 'w'), default=float)
print('n', n, 'best', best)
