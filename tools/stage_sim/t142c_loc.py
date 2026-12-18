# T142c 레이저 국소 조정: 레이저 둘의 phase·aim·reach를 흔들어 출발 창 Lw <= LWMAX 안에서 좋은 칸 수 G 최대(그 뒤 robust 확인).
# python t142c_loc.py <json>[:i] <seed> <secs> → t142c_loc_<seed>.json
import sys, os, json, time, copy, numpy as np, t142c_g as S
fn, _, ix = sys.argv[1].partition(':'); l = json.load(open(fn))
if ix: l = l[int(ix)][1]
r = np.random.default_rng(int(sys.argv[2])); secs = float(sys.argv[3]); t0 = time.time(); ST = tuple(int(x) for x in os.environ.get('LST', '8,8,4,15,4').split(',')); LWMAX = float(os.environ.get('LWMAX', 0.36))
def ev(l):
    ax, o = S.lattice(l, ST); g = S.need2(o['res'] == 1)
    return float(g.any(axis=(1, 2, 3, 4)).mean()), int(g.sum())
def obj(Lw, G): return G*(1.0 if Lw <= LWMAX else max(0.0, 1 - 8*(Lw - LWMAX)))
Lw, G = ev(l); best = (obj(Lw, G), Lw, G, l); print('start', Lw, G, flush=True)
while time.time() - t0 < secs:
    q = copy.deepcopy(best[3])
    for t in q['turret']:
        if r.random() < 0.6: t['phase'] = round(float((t['phase'] + r.normal(0, 0.12)) % 2.0), 2)
        if r.random() < 0.4: t['aim'] = round(t['aim'] + float(r.normal(0, 2.0)), 2)
        if r.random() < 0.3: t['p'] = [round(t['p'][0] + float(r.normal(0, 10)), 1), round(t['p'][1] + float(r.normal(0, 10)), 1)]
        if r.random() < 0.3: t['reach'] = round(t['reach'] + float(r.normal(0, 20)), 1)
    if r.random() < 0.3:
        o_ = list(q['storm'][0]['orbit']); o_[4] = round(float(o_[4] + r.normal(0, 0.15)), 4); q['storm'][0]['orbit'] = o_
    if S.idle_any(q, 4): continue
    Lw, G = ev(q); o = obj(Lw, G)
    if o > best[0]: best = (o, Lw, G, q); print(round(time.time() - t0), 'better', Lw, G, flush=True); json.dump(q, open(f't142c_loc_{sys.argv[2]}.json', 'w'))
print('best', best[:3])
