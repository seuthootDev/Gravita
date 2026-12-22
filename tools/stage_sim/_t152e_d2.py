import sys, json, numpy as np, t152e_g as g
P = json.load(open(sys.argv[1])); i = int(sys.argv[2]) if len(sys.argv) > 2 else 0; o, l, S = P[i]; M = 600
r = np.random.default_rng(3); t = int(round(l['fuel']*60)); n1 = r.integers(2, t + 1, M)
X = [np.arange(0, 720, 4), r.integers(0, 151, M), n1, r.integers(0, 221, M), np.maximum(0, (r.random(M)*(t - n1 + 1)).astype(int))]
w = g.res(l, X) == 1; A = w.any(1); w0 = g.res(l, g.z(X, 4)) == 1; hold = X[2] >= t - 1
print('tank', t, 'win L', round(float(A.mean()), 3), 'no-push2 L', round(float((w0.any(1) & A).sum()/A.sum()), 3), 'no-push2 non-hold L', round(float((w0[:, ~hold].any(1) & A).sum()/A.sum()), 3), 'no-push2 wins by N1', np.bincount(X[2][np.where(w0)[1]], minlength=t + 1)[1:].tolist())
