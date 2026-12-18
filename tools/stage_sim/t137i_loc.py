# T137i 국소 탐색: 거성·마그네타 위상, 요정·액체질소·행성 L·마그네타·Goal 자리, v0를 조금 흔들어 evals 점수로 고름(방치 WIN이면 버림).
#  python t137i_loc.py <in.json> <idx> <seed> <secs> <out.json>   (in이 목록이면 idx번째)
import sys, os, json, time, copy, numpy as np
import t137i_g as S
J = json.load(open(sys.argv[1])); l0 = J[int(sys.argv[2])][1] if isinstance(J, list) else J
r = np.random.default_rng(int(sys.argv[3])); secs = float(sys.argv[4]); out = sys.argv[5]
def jit(p, s): return (round(float(p[0] + r.normal(0, s)), 1), round(float(p[1] + r.normal(0, s)), 1))
BODY = {0: 40, 1: 50, 2: 62}
def clear(l):  # Goal(26)·별이 몸체·코로나에 붙지 않게(그림 겹침 금지)
    G = np.array(l['G'])
    for p in l['planets']:
        if np.hypot(*(G - p['p'])) < BODY[p['cls']] + 26 + float(os.environ.get('GCLR', 34)): return False
    return all(np.hypot(*(G - s['p'])) >= 112 + 98 + 40 for s in l['sun'])
def tot(l):
    if not clear(l): return 0.0, None
    s = S.evals(l)
    return (s['score'] if s else 0.0), s
sc, s0 = tot(l0); best = (sc if not S.idle_any(l0) else 0.0, l0, s0); print('start', round(best[0], 3), s0, flush=True); t0 = time.time()
while time.time() - t0 < secs:
    l = copy.deepcopy(best[1]); k = int(r.integers(0, 9)); pl = l['planets']
    if k == 0: l['sun'][0]['phase'] = round(float(r.uniform(0, 5)), 2)
    elif k == 1: pl[-1]['phase'] = round(float(r.uniform(0, 5)), 2)
    elif k == 2: j = int(r.integers(0, len(pl))); pl[j]['p'] = jit(pl[j]['p'], 12)
    elif k == 3: l['G'] = jit(l['G'], 15)
    elif k == 4: j = int(r.integers(0, len(pl))); pl[j]['p'] = jit(pl[j]['p'], 35)
    elif k == 5: l['v0'] = (round(l['v0'][0] + float(r.normal(0, 5)), 2), round(l['v0'][1] + float(r.normal(0, 5)), 2))
    elif k == 6: l['sun'][0]['p'] = jit(l['sun'][0]['p'], 8)
    elif k == 7: pl[0]['fan'] = round(pl[0]['fan'] + float(r.normal(0, 10)), 1)
    else: l['fuel'] = round(max(0.25, l['fuel'] + float(r.normal(0, 0.04))), 2)
    sc, s = tot(l)
    if sc > best[0] and not S.idle_any(l):
        best = (sc, l, s); print(round(time.time() - t0), round(sc, 3), s, flush=True); json.dump(l, open(out, 'w'), default=float)
print('done', round(best[0], 3), best[2])
