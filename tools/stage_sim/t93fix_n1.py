# INBOX 93 바늘: 현재 배치에서 a마다 이기는 n1 폭(n2·c 자유) — L, n0 고정
import numpy as np, sim33, t132c_lay as T, t132c_loc as Lc, sys, time
L = int(sys.argv[1]) if len(sys.argv) > 1 else 414; n0 = int(sys.argv[2]) if len(sys.argv) > 2 else 26
l = T.lay(fuel=Lc.F); t0 = time.time()
As = np.arange(230, 290, 2); N1 = np.arange(4, 60); N2 = np.arange(10, 61, 3); Cs = (0, 5, 10, 20)
# 1) 웜홀 도착 프레임
A = np.repeat(As, len(N1)); N = np.tile(N1, len(As))
lb = T.lay(fuel=5.0, sun=dict(T.SUN, period=0), tanker=None, seal=None)
r = sim33.run(lb, 0*A, n0+0*A, A2=A, B2=A+N, maxf=750, trace=True); tr = r['tr']
Xs = np.array([t[0] for t in tr]); Ys = np.array([t[1] for t in tr]); h = np.hypot(Xs-T.X[0], Ys-T.X[1]) < 3
W = np.where(h.any(0), h.argmax(0), -1); ok = np.where(W >= 0)[0]
print('reach exit', len(ok), '/', len(A))
Q = np.array([(i, c, n2) for i in ok for c in Cs for n2 in N2])
i = Q[:, 0]
rr = sim33.run(l, L+0*i, L+n0+0*i, A2=L+A[i], B2=L+A[i]+N[i], A3=L+W[i]+Q[:, 1], B3=L+W[i]+Q[:, 1]+Q[:, 2], L=L, maxf=L+1500)
win = np.zeros(len(A), bool); win[np.unique(i[rr['res'] == 1])] = True
for a in As:
    m = A == a; s = ''.join('#' if w else ('.' if W[k] >= 0 else ' ') for k, w in zip(np.where(m)[0], win[m]))
    print(a, s)
print('time', round(time.time()-t0))
