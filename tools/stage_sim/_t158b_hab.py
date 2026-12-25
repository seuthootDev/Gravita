# T158b 셋째 바퀴: 블랙홀 A(층 1만)·B(층 2만)를 함께 다시 놓기 — 층 3 그대로. 쌍마다 겹침 ov ≤ .2, 창 15~22%, 강화 바뀜(캐링턴·FRB = 층 1, 건 = 층 2) ≥ .3
# python _t158b_hab.py <in.json> <idx> <out.json> [ntry]
import sys, json, copy, numpy as np
from t158b_opt import *
f, ix, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; nt = int(sys.argv[4]) if len(sys.argv) > 4 else 300
o, l, _ = json.load(open(f))[ix]; r = np.random.default_rng(6); kg = l['_i']['kg']
def cands(m, key, okp):
    l0 = copy.deepcopy(l); l0.pop(key); qs = sweep(pl(l0), m, 700, trace=True); tr = qs['tr']; out = []
    for t in range(nt):
        i = int(r.integers(len(LS))); e = len(tr) - 1 if qs['res'][i] == 0 else int(qs['fr'][i]) - 2
        if e < kg + 30: continue
        fr = int(r.integers(kg + 15, e)); p = (float(tr[fr][0][i]), float(tr[fr][1][i]))
        if not inb(p, 60) or dist(p, l['ship']) < 250 or dist(p, l['G']) < 120 or not okp(p): continue
        l2 = dict(l, **{key: rd(p)}); b = sweep(pl(l2), m)['res'] == 17
        if not (.14 <= b.mean() <= .23): continue
        if m == 1:
            c = min(chg(b, sweep(pl(orig(l2, 'geo', 0)), 1)['res'] == 17), chg(b, sweep(pl(orig(l2, 'planets', FR)), 1)['res'] == 17))
        else: c = chg(b, sweep(pl(orig(l2, 'turret', 0)), 2)['res'] == 17)
        if c >= .3: out.append((rd(p), b, round(c, 2)))
    return out
CA = cands(1, 'HA', lambda p: dist(p, l['planets'][PL]['p']) > 150); print('HA cands', len(CA), flush=True)
CB = cands(2, 'HB', lambda p: True); print('HB cands', len(CB), flush=True)
P = []
for pa, a, ca in CA:
    for pb, b, cb in CB:
        if dist(pa, pb) < 300: continue
        ov = float((a & b).sum()/max(1, min(a.sum(), b.sum()))); P.append((round(ov, 2), round(float(a.mean()), 3), round(float(b.mean()), 3), ca, cb, pa, pb))
P.sort(key=lambda x: (x[0], -min(x[3], x[4])))
for x in P[:10]: print(x)
if P: l['HA'], l['HB'] = P[0][5], P[0][6]; json.dump([[{'hab': P[0][:5]}, l, []]], open(out, 'w'))
