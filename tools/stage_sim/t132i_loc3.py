# T132i 지역 탐색(밀기 하나): python t132i_loc3.py <in.json> <out.json> <secs> <seed> [regoal]
import sys, json, copy, time, numpy as np, t132i_s3 as S3, t132i_s as S
exec(open('t132i_loc.py', encoding='utf-8').read().split('def score')[0].split('l0 = json.load')[0])
l0 = json.load(open(sys.argv[1])); l0 = l0[0][1] if isinstance(l0, list) else l0; l0.pop('_dn', None); l0.pop('_up', None)
secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]))
exec('def mut' + open('t132i_loc.py', encoding='utf-8').read().split('def mut')[1].split('best, bs')[0])
def score(l):
    s = S3.evals(l)
    if not s or s['idle']: return 0, s
    st = (6, 8, 3); W0 = S3.lattice(l, st)[1] == 1
    for k in ('tanker', 'fire', 'sprite'):
        W1 = S3.lattice(S.without(l, k), st)[1] == 1; s['d_' + k] = round(float((W0 ^ W1).sum()/max(W0.sum(), 1)), 3)
    return s['score'] * min(1, s['d_tanker']*3)**2 * min(1, s['d_fire']*4), s
if len(sys.argv) > 5:
    for i in range(60):
        q = S3.place_goal(r, copy.deepcopy(l0), 'up' if i % 2 else 'dn')
        if q:
            v, s = score(q); print('goal try', i, round(v, 2), s and {k: s[k] for k in ('W', 'gcap', 'gdn', 'hold', 'Lw')}, flush=True)
            if v > 0 and (not 'bv' in dir() or v > bv): bv, bl = v, q
    l0 = bl
best, bs = score(l0); print('start', round(best, 2), bs, flush=True); cur = l0; t0 = time.time(); n = 0
while time.time() - t0 < secs:
    n += 1; q = mut(cur)
    if r.random() < .3: q = mut(q)
    if r.random() < .2: q['G'] = (q['G'][0] + r.normal(0, 20), q['G'][1] + r.normal(0, 20))
    v, s = score(q)
    if v > best:
        best, cur = v, q; print(n, round(v, 2), {k: s[k] for k in ('W', 'gup', 'gcap', 'gdn', 'gnone', 'hold', 'Lw', 'Gfrac', 'fuel_ok', 'd_tanker', 'd_fire', 'd_sprite')}, flush=True)
        json.dump(cur, open(sys.argv[2], 'w'), default=float)
print('n', n, 'best', best)
