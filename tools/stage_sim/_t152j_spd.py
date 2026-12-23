# 앞선 후보에서 이긴 입력의 Goal 도착 속력(trace 차분): 밀기 2 있음/없음
import sys, json, numpy as np, os
import t152j_g as J, t152c_g as g
o, l, S = json.load(open(sys.argv[1]))[int(sys.argv[2]) if len(sys.argv) > 2 else 0]
X = J.X_(l)
def sp(X):
    q = J.go(l, g.fl_(X), trace=True); w = q['res'] == 1; fr = q['fr']
    x = np.array([t[0] for t in q['tr']]); y = np.array([t[1] for t in q['tr']]); i = np.where(w)[0]; f = np.clip(fr[i], 2, len(x) - 1)
    v = np.hypot(x[f - 1, i] - x[f - 2, i], y[f - 1, i] - y[f - 2, i])*60
    return v
print(list(J.go(l, [[s] for s in S], trace=True).keys()))
a = sp(X); b = sp(g.z(X, 4)); c = sp(g.z(X, 2))
for nm, v in [('both', a), ('no p2', b), ('no p1', c)]:
    print(nm, len(v), [int((v >= t).sum()) for t in (300, 330, 345, 352)], np.percentile(v, [10, 50, 90]).round() if len(v) else '')
