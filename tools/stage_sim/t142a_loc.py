# T142a 국소 탐색: 배치 하나를 조금씩 흔들어 evals 점수(창 ≤ 38% · 정거장 필요 · 용암 관여 · 혜성 무효 = 창 넓어짐)를 올림.
# python t142a_loc.py <in.json> <out.json> <secs> [seed]   (in = t142a_g_*.json 목록이면 첫 항목)
import sys, os, json, time, copy, numpy as np, t142a_g as S
J = json.load(open(sys.argv[1])); s0, l = (J[0] if isinstance(J, list) and isinstance(J[0], list) else (None, J))
out = sys.argv[2]; secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 0)
def sc(l):
    s = S.evals(l); return (s['score'] if s else -1.0), s
best, bs = sc(l); print('start', bs, flush=True); t0 = time.time()
def jit(p, d): return (round(p[0] + float(r.normal(0, d)), 1), round(p[1] + float(r.normal(0, d)), 1))
while time.time() - t0 < secs:
    q = copy.deepcopy(l); k = r.integers(0, 7)
    lava = [p for p in q['planets'] if p.get('ab') == 'fire'][0]; pm = [p for p in q['planets'] if not p.get('ab')][0]
    if k == 0: lava['p'] = jit(lava['p'], 15)
    elif k == 1: c = q['comet'][0]; c['phase'] = round(float((c['phase'] + r.normal(0, 0.4)) % 5), 2)
    elif k == 2: c = q['comet'][0]; f = float(r.uniform(0.85, 1.15)); c['v'] = (round(c['v'][0]*f, 1), round(c['v'][1]*f, 1))
    elif k == 3: a = q['ast'][0]; a['phase'] = round(float((a['phase'] + r.normal(0, 0.4)) % 5), 2)
    elif k == 4: q['G'] = jit(q['G'], 12)
    elif k == 5: pm['p'] = jit(pm['p'], 10)
    elif k == 6: q['charger'] = [jit(q['charger'][0], 10)]
    v, s = sc(q)
    if v > best: best, bs, l = v, s, q; json.dump(l, open(out, 'w')); print(round(time.time() - t0), 'k', k, s, flush=True)
json.dump(l, open(out, 'w')); print('best', bs)
