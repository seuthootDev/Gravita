# T137j 국소 탐색(t137i_loc 틀): 위상(레이저·펄서·거성)·자리(용암·펄서·반사판·띠·레이저·거성·임시 Goal)·각(반사판·띠)·v0·연료를 흔들어
#  t137j_g.evals 점수로 고름(방치 WIN이면 버림). python t137j_loc.py <in.json> <idx> <seed> <secs> <out.json>
import sys, os, json, time, copy, numpy as np
import t137j_g as S
J = json.load(open(sys.argv[1])); l0 = J[int(sys.argv[2])][1] if isinstance(J, list) else J
r = np.random.default_rng(int(sys.argv[3])); secs = float(sys.argv[4]); out = sys.argv[5]
def jit(p, s): return (round(float(p[0] + r.normal(0, s)), 1), round(float(p[1] + r.normal(0, s)), 1))
def clear(l):  # 임시 Goal(웜홀 입구)이 몸체·코로나에 붙지 않게
    G = np.array(l['G'])
    for p in l['planets']:
        if np.hypot(*(G - p['p'])) < 50*1.3 + 60 + 30: return False
    if any(np.hypot(*(G - np.array(o['p']))) < 70 for o in l['pulsar'] + l['turret'] + l['refl']): return False
    return all(np.hypot(*(G - s['p'])) >= 112 + 98 + 40 for s in l['sun'])
def tot(l):
    if not clear(l): return 0.0, None
    s = S.evals(l)
    return (s['score'] if s else 0.0), s
sc, s0 = tot(l0); best = (sc if not S.idle_any(l0, 2) else 0.0, l0, s0); print('start', round(best[0], 3), s0, flush=True); t0 = time.time()
gi = [i for i, s in enumerate(l0['sun']) if not s.get('fin')][0]
while time.time() - t0 < secs:
    l = copy.deepcopy(best[1]); k = int(r.integers(0, 12))
    if k == 0: l['sun'][gi]['phase'] = round(float(r.uniform(0, 5)), 2)
    elif k == 1: l['pulsar'][0]['phase'] = round(float(r.uniform(0, 2)), 2)
    elif k == 2: l['turret'][0]['phase'] = round(float(r.uniform(0, 5)), 2)
    elif k == 3:
        grp = [l['planets'][0], l['pulsar'][0], l['refl'][0], l['wind'][0], l['turret'][0]]; o = grp[int(r.integers(0, len(grp)))]; o['p'] = jit(o['p'], 10)
    elif k == 4:
        if os.environ.get('NOG'): l['planets'][0]['p'] = jit(l['planets'][0]['p'], 15)
        else: l['G'] = jit(l['G'], 15)
    elif k == 5: l['v0'] = (round(l['v0'][0] + float(r.normal(0, 5)), 2), round(l['v0'][1] + float(r.normal(0, 5)), 2))
    elif k == 6: l['sun'][gi]['p'] = jit(l['sun'][gi]['p'], 8)
    elif k == 7: l['refl'][0]['ang'] = round(l['refl'][0]['ang'] + float(r.normal(0, 0.06)), 4)
    elif k == 8: l['wind'][0]['ang'] = round(l['wind'][0]['ang'] + float(r.normal(0, 6)), 2)
    elif k == 9: l['fuel'] = round(max(0.3, l['fuel'] + float(r.normal(0, 0.04))), 2)
    elif k == 10: l['turret'][0]['aim'] = round(l['turret'][0]['aim'] + float(r.normal(0, 5)), 2)
    else: o = [l['planets'][0], l['pulsar'][0], l['refl'][0], l['wind'][0]][int(r.integers(0, 4))]; o['p'] = jit(o['p'], 30)
    sc, s = tot(l)
    if sc > best[0] and not S.idle_any(l, 2):
        best = (sc, l, s); print(round(time.time() - t0), round(sc, 3), s, flush=True); json.dump(l, open(out, 'w'), default=float)
print('done', round(best[0], 3), best[2])
