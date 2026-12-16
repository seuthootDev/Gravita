# T132i 지역 탐색(렌즈 배치 4): python t132i_loc4.py <in.json> <out.json> <secs> <seed>
import sys, json, copy, time, numpy as np, t132i_s4 as S4, t132i_s as S
l0 = json.load(open(sys.argv[1])); l0 = l0[0][1] if isinstance(l0, list) else l0
secs = float(sys.argv[3]); r = np.random.default_rng(int(sys.argv[4]))
exec('def mut' + open('t132i_loc.py', encoding='utf-8').read().split('def mut')[1].split('best, bs')[0])
def score(l):
    s = S4.evals(l)
    if not s or s['idle'] or s['score'] <= 0: return 0, s
    W0 = S.lattice(l, A2=S4.A2W)[1] == 1
    for k in ('tanker', 'fire'):
        W1 = S.lattice(S.without(l, k), A2=S4.A2W)[1] == 1; s['d_' + k] = round(float((W0 ^ W1).sum()/max(W0.sum(), 1)), 3)
    return s['score'] * min(1, s['d_tanker']*3) * min(1, s['d_fire']*4), s
best, bs = score(l0); print('start', round(best, 2), bs, flush=True); cur = l0; t0 = time.time(); n = 0
while time.time() - t0 < secs:
    n += 1; q = mut(cur)
    if r.random() < .3: q = mut(q)
    if r.random() < .15: q['G'] = (q['G'][0] + r.normal(0, 15), q['G'][1] + r.normal(0, 15))
    v, s = score(q)
    if v > best:
        best, cur = v, q; print(n, round(v, 2), {k: s[k] for k in ('W', 'G', 'gcap', 'gdn', 'gnone', 'n2free', 'hold', 'Lw', 'fuel_ok', 'd_tanker', 'd_fire')}, flush=True)
        json.dump(cur, open(sys.argv[2], 'w'), default=float)
print('n', n, 'best', best)
