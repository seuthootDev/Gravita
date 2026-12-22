# T152c 두 번째 시도: g3 배치(planets S·요정·TGF·용암, turret 극저온·빙결)에서 기믹별 관여 진단 + 용암·Goal·연료 국소 탐색.
# python t152c_lv3.py <in.json> <seed> <secs> [save out.json]
import sys, json, time, copy, numpy as np, t152c_g as g, t152c_lv as E
g.TG = 2; l0 = json.load(open(sys.argv[1]))[0]; o, l, S = l0; r = np.random.default_rng(int(sys.argv[2])); t0 = time.time()
def diag(l):
    X = E.X_(l); w = E.W(l, X); n = max(1, int(w.sum())); out = {}
    for nm, k, m in [('cryo', ('turret', 0), 'off'), ('frz', ('turret', 1), 'off'), ('frz-', ('turret', 1), 'rm'), ('sprite', ('planets', 1), 'off'), ('tgf', ('planets', 2), 'off'), ('lava', ('planets', 3), 'off'), ('S-', ('planets', 0), 'rm'), ('refl-', ('refl', 0), 'rm')]:
        v = E.W(g.rm(l, k) if m == 'rm' else g.off(l, k), X); out[nm] = (round(float((w & ~v).sum()/n), 2), round(float((v & ~w).sum()/n), 2))
    return out
def ev2(l):
    s, m = E.ev(l)
    if s <= 0: return s, m
    X = E.X_(l); w = E.W(l, X); n = max(1, int(w.sum())); v = E.W(g.off(l, ('planets', 2)), X); tg = float(((w & ~v).sum() + (v & ~w).sum())/n)
    lv = m.get('lv', 0); return s*np.exp(-3*max(0, .3 - tg))*(1 + 0*lv), dict(m, tg=round(tg, 2)) if True else 0
    return s, dict(m, tg=round(tg, 2))
print('diag', diag(l), flush=True); best = (ev2(l), l); print('start', best[0], flush=True)
while time.time() - t0 < float(sys.argv[3]):
    l2 = copy.deepcopy(best[1]); k = r.integers(0, 8)
    if k >= 5:
        q = l2['planets'][2]
        if k == 5: q['p'] = g.rd(np.array(q['p']) + r.normal(0, 30, 2))
        elif k == 6: q['phase'] = round(int(r.integers(0, 240))/60, 4)
        else: q['phase'] = round((q['phase'] + r.normal(0, .15)) % 4, 4)
    elif k <= 1: p = l2['planets'][3]; p['p'] = g.rd(np.array(p['p']) + r.normal(0, 45 if k == 0 else 15, 2))
    elif k == 2: l2['planets'][3]['cls'] = int(r.integers(0, 3))
    elif k == 3: l2['fuel'] = round(float(np.clip(l2['fuel'] + r.choice([-1, 1])*.0167, .1, .2)), 4)
    else: l2['G'] = g.rd(np.array(l2['G']) + r.normal(0, 12, 2))
    P = [q['p'] for q in l2['planets']]
    if not g.inb(P[3], 55) or min(g.dist(P[2], q) for q in P[:2] + P[3:]) < 170 or min(g.dist(P[3], q) for q in P[:3] + [l2['G'], l2['refl'][0]['p']] + [t['p'] for t in l2['turret']]) < 150 or not g.inb(l2['G'], 55): continue
    e = ev2(l2)
    if e[0] > best[0][0]: best = (e, l2); print(round(time.time() - t0), e, P[3], l2['planets'][3]['cls'], l2['fuel'], l2['G'], flush=True)
print('end', best[0]); print('diag', diag(best[1]))
if 'save' in sys.argv: json.dump([[o, best[1], S]], open(sys.argv[-1], 'w')); print('saved')
