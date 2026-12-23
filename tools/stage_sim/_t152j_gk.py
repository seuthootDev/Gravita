import copy, numpy as np, math, t152j_lay as Y, t152j_g as g
l0, S, R = Y.load(); l = Y.full(l0, R); X = g.X_(l0, 600); P = g.g.fl_(X)
lg = copy.deepcopy(l); lg['G'] = (9999., 9999.); qq = g.F.run(lg, *[[x] for x in S], maxf=500, trace=True); T = np.array([[a[m][0] for m in range(4)] for a in qq['tr']])
f0 = 358
for k in range(-10, 40, 5):
    G = tuple(T[f0 + k, :2].round(1)); l1 = dict(l, G=G); w = (Y.go(l1, P)['res'] == 1); out = [round(float(w.reshape(len(X[0]), -1).any(1).mean()), 3), int(w.sum())]
    for i in range(3):
        l2 = copy.deepcopy(l1); l2['planets'].pop(1 + i); out.append(int((Y.go(l2, P)['res'] == 1).sum()))
    print(k, G, out)
