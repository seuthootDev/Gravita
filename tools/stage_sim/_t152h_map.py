import sys, json, numpy as np, t152h_g as h, t152c_g as g
f, i = sys.argv[1], int(sys.argv[2]); o, l, S = json.load(open(f))[i]; sol = json.loads(sys.argv[3]); t = g.tk(l)
print('tank', t, 'fuel', l['fuel'], 'sol', sol)
L, a, n1, gg, n2 = sol
N1, N2 = np.meshgrid(np.arange(0, t + 1), np.arange(0, 61), indexing='ij')
q = h.go(l, [np.full(N1.size, L), np.full(N1.size, a), N1.ravel(), np.full(N1.size, a + n1 + gg) - a - N1.ravel(), N2.ravel()]); r = q['res'].reshape(N1.shape)
print('N1 rows x N2 0..60 (abs a2 fixed)')
for k in range(t + 1): print(f'{k:3d}', ''.join('#' if v == 1 else '.' for v in r[k]))
A, G = np.meshgrid(np.arange(0, 60), np.arange(0, 160, 2), indexing='ij')
q = h.go(l, [np.full(A.size, L), A.ravel(), np.full(A.size, n1), G.ravel(), np.full(A.size, n2)]); r = q['res'].reshape(A.shape)
print('a1 rows (step 1) x g 0..158 step 2')
for k in range(0, 60, 2): print(f'{k:3d}', ''.join('#' if v == 1 else '.' for v in r[k]))
