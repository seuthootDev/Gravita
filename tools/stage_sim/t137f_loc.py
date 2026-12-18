# T137f 국소 탐색: 위상(펄서 둘·건)·제트 방향·자리 조금 흔들어 evals 점수(LWT 낮춤)로 고름. python t137f_loc.py <in.json> <idx> <seed> <secs> <out.json>
import sys, os, json, time, copy, numpy as np
os.environ.setdefault('LWT', '0.33'); os.environ.setdefault('LWK', '8')
import t137f_g as S
J = json.load(open(sys.argv[1])); l0 = J[int(sys.argv[2])][1] if isinstance(J, list) else J
r = np.random.default_rng(int(sys.argv[3])); secs = float(sys.argv[4]); out = sys.argv[5]
def jit(p, s): return (float(p[0] + r.normal(0, s)), float(p[1] + r.normal(0, s)))
s0 = S.evals(l0); best = (s0['score'] if s0 and not S.idle_any(l0, 1) else 0, l0, s0); print('start', s0, flush=True); t0 = time.time()
while time.time() - t0 < secs:
    l = copy.deepcopy(best[1]); k = r.integers(0, 5)
    if k == 0: l['pulsar'][0]['phase'] = round(float(r.uniform(0, 2)), 2)
    elif k == 1: l['pulsar'][1]['phase'] = round(float(r.uniform(0, 4)), 2)
    elif k == 2: l['turret'][0]['phase'] = round(float(r.uniform(0, 4)), 2)
    elif k == 3: l['planets'][0]['dir'] = round(l['planets'][0]['dir'] + float(r.normal(0, 8)), 2)
    else:
        j = r.integers(0, 3)
        if j == 0: l['pulsar'][1]['p'] = jit(l['pulsar'][1]['p'], 12)
        elif j == 1: l['planets'][0]['p'] = jit(l['planets'][0]['p'], 8)
        else: l['G'] = jit(l['G'], 15)
    s = S.evals(l)
    if s and s['score'] > best[0] and not S.idle_any(l, 1):
        best = (s['score'], l, s); print(round(time.time() - t0), s, flush=True); json.dump(l, open(out, 'w'), default=float)
print('done', best[2])
