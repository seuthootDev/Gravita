# T142b 분석: python t142b_an.py <json> <idx>  — 기본·변형별 이긴 칸·좋은 칸·창·깊이
import sys, json, numpy as np, t142b_g as g
_j = json.load(open(sys.argv[1])); l = _j[int(sys.argv[2])][1] if isinstance(_j, list) else _j
st = tuple(int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '6,8,4,15,4').split(','))
print(json.dumps(l, default=float))
for v in ('base', 'sm_down', 'pu_off', 'sm_plain', 'no_refl', 'no_bh'):
    q = l if v == 'base' else g.variant(l, v)
    idle = g.idle_any(q, 2)
    ax, o = g.lattice(q, st); W = o['res'] == 1; gd = g.goodmask(o, W) & ~W[..., :1] & ~W[:, :, :1]
    Lw = gd.any(axis=(1, 2, 3, 4)).mean()
    print(v, 'idle', idle, 'W', int(W.sum()), 'good', int(gd.sum()), 'Lw', round(float(Lw), 3), 'd', g.depth(gd, st),
          'Lset', [int(x) for x in ax[0][gd.any(axis=(1, 2, 3, 4))]], flush=True)
