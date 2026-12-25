# T158b 셋째 바퀴: 블랙홀 B만 다시 놓기(층 3엔 HB 없음 -> 층 3 결과 그대로). 층 1 이긴 L과 겹침 ov ≤ .2, 창 15~22%, 건 원본 바뀜 ≥ .3
# python _t158b_hb.py <in.json> <idx> <out.json> [ntry]
import sys, json, copy, numpy as np
from t158b_opt import *
f, ix, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; nt = int(sys.argv[4]) if len(sys.argv) > 4 else 400
o, l, _ = json.load(open(f))[ix]; r = np.random.default_rng(5)
a = sweep(pl(l), 1)['res'] == 17
l0 = copy.deepcopy(l); l0.pop('HB'); qs = sweep(pl(l0), 2, 700, trace=True); tr = qs['tr']; kg = l['_i']['kg']
lo = orig(l0, 'turret', 0); qo = sweep(pl(lo), 2, 700, trace=True); tro = qo['tr']
res = []
for t in range(nt):
    i = int(r.integers(len(LS))); e = len(tr) - 1 if qs['res'][i] == 0 else int(qs['fr'][i]) - 2
    if e < kg + 30: continue
    fr = int(r.integers(kg + 15, e)); p = (float(tr[fr][0][i]), float(tr[fr][1][i]))
    if not inb(p, 60) or dist(p, l['HA']) < 300 or dist(p, l['ship']) < 250 or dist(p, l['G']) < 120: continue
    l2 = dict(l, HB=rd(p)); b = sweep(pl(l2), 2)['res'] == 17; w = b.mean()
    if not (.14 <= w <= .23): continue
    ov = float((a & b).sum()/max(1, min(a.sum(), b.sum())))
    b2 = sweep(pl(orig(l2, 'turret', 0)), 2)['res'] == 17; ch = chg(b, b2)
    res.append((round(ov, 2), round(float(w), 3), round(ch, 2), rd(p)))
res.sort(key=lambda x: (x[0] > .2, -min(x[2], .5), x[0]))
for x in res[:12]: print(x)
if res:
    l['HB'] = res[0][3]; json.dump([[{'hb': res[0]}, l, []]], open(out, 'w'))
