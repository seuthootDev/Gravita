# T152j 피날레 후보 검사: python t152j_finchk.py <json> [i] [png]
# 출구 앞뒤 0~10px(0.25 걸음) Goal 비율 · 속력 허용 폭(v-δ에서 Goal, 상한은 v 그대로) · 행성 하나씩 뺀 Goal(전 DV) · 그림
import sys, json, numpy as np
_a = sys.argv; sys.argv = sys.argv[:1]; import t152j_fin as F; sys.argv = _a
b = json.load(open(sys.argv[1]))[int(sys.argv[2]) if len(sys.argv) > 2 else 0]; b['ss'] = []; E = tuple(b['G']); n = b['n'] + 400
DV = np.arange(0., 10.01, .25); ok = [F.path(b, n, dv, G=E)[0] == 1 for dv in DV]; print('DV 0~10 ok', round(float(np.mean(ok)), 3), 'fail at', [float(d) for d, o in zip(DV, ok) if not o])
import sim42 as M, math
def pv(vv, dv=0.):
    a = math.radians(b['h0']); l = dict(ship=(dv*math.cos(a), dv*math.sin(a)), v0=(vv*math.cos(a), vv*math.sin(a)), wb=(-3000, -3000, 6000, 6000), fuel=.1, margin=0., vmax=float(b['v']), planets=[dict(p=q, cls=2) for q in b['pl']], G=E, GR=40.)
    return int(M.run(l, [10**6], [10**6], maxf=n)['res'][0])
vs = [d for d in range(-60, 1, 2) if all(pv(b['v'] + d, dv) == 1 for dv in (0., 2., 4., 6.))]; print('speed ok (v + d, d in)', vs[:1], '..', vs[-1:], 'count', len(vs))
for i in range(3): print('remove', i, 'goal', float(np.mean([F.path(b, n, dv, pl=b['pl'][:i] + b['pl'][i+1:], G=E)[0] == 1 for dv in DV])))
print('all off goal', float(np.mean([F.path(b, n, dv, pl=[], G=E)[0] == 1 for dv in DV[::4]])))
if len(sys.argv) > 3:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 6))
    for dv in DV[::8]: _, _, X = F.path(b, n, dv, G=E); ax.plot(X[:, 0], X[:, 1], lw=.6)
    for i in range(3):
        _, _, X = F.path(b, n, 0., pl=b['pl'][:i] + b['pl'][i+1:], G=E); ax.plot(X[:, 0], X[:, 1], 'k:', lw=.6)
    for p in b['pl']:
        for rr, st in ((62, 'b-'), (140, 'y--'), (280, 'c:')): ax.add_patch(plt.Circle(p, rr, fill=False, ls=st[1:], color=st[0]))
    ax.add_patch(plt.Circle(E, 40, color='g', alpha=.4)); ax.set_aspect('equal'); ax.invert_yaxis(); ax.set_xlim(-200, 1300); ax.set_ylim(500, -600); fig.savefig(sys.argv[3], dpi=80)
