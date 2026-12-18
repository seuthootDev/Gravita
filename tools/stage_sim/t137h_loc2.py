# T137h 본 맵 2 국소 탐색: Goal·반사판·출구·레이저 3·4를 흔들어 점수 = 가속 반사판 관여(rb 낮게) · 깊이 · 창 0.2~0.38 · 방치 WIN 0.
# python t137h_loc2.py <in.json> <idx> <seed> <secs> <out.json>
import sys, os, json, time, copy, math, numpy as np, sim35
import t137h_g2 as S
d = json.load(open(sys.argv[1])); c0 = d[int(sys.argv[2])][1] if isinstance(d, list) else d
r = np.random.default_rng(int(sys.argv[3])); secs = float(sys.argv[4]); out = sys.argv[5]
def jit(p, s): return (float(p[0] + r.normal(0, s)), float(p[1] + r.normal(0, s)))
def ok(c):
    g, f, w, bm = [float(x) for x in os.environ.get('CDMIN', '245,200,200,70').split(',')]  # INBOX 2026-12-18 ÷2: 길이 넓어져 문턱을 바꿀 수 있게
    if S.cd(c['G']) < g or S.cd(c['rf']['p']) < f or S.cd(c['W2']) < w: return False
    if not all(S.beam_ok(t, bm) for t in c['las']): return False
    l = S.lay2(c)
    return not any(sim35.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1 for L in range(0, S.PER, 2))
def ev(c):
    s = S.evals(c)
    if not s: return 0, s
    lw = s['Lw']
    sc = (1.15 - s['rb'])**2*min(s['d'], 9)**2/16*np.log1p(s['W'])*(1 - s['hold'])*(1.0 if 0.2 <= lw <= 0.38 else max(0.02, 1 - 10*min(abs(lw - 0.2), abs(lw - 0.38))))
    return sc, s
best_sc, best_s = ev(c0); best = c0; print('start', round(best_sc, 4), best_s, flush=True); t0 = time.time()
while time.time() - t0 < secs:
    c = copy.deepcopy(best); k = r.integers(0, 8)
    if k == 0: c['G'] = jit(c['G'], 15)
    elif k == 1: c['rf']['p'] = jit(c['rf']['p'], 10)
    elif k == 2: c['rf']['ang'] = round(c['rf']['ang'] + float(r.normal(0, 0.08)), 4)
    elif k == 3: c['W2'] = jit(c['W2'], 12)
    elif k == 4: t = c['las'][int(r.integers(0, 2))]; t['phase'] = round(float(r.uniform(0, 4)), 3)
    elif k == 5: t = c['las'][int(r.integers(0, 2))]; t['aim'] = round(t['aim'] + float(r.normal(0, 5)), 2)
    elif k == 6: c['fuel'] = round(min(0.9, max(0.25, c['fuel'] + float(r.normal(0, 0.05)))), 2)
    else: c['G'] = jit(c['G'], 40)
    if not ok(c): continue
    sc, s = ev(c)
    if sc > best_sc:
        best_sc, best_s, best = sc, s, c; print(round(time.time() - t0), round(sc, 4), s, flush=True); json.dump(c, open(out, 'w'), default=float)
print('done', best_s)
