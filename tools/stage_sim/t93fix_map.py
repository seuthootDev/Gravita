# INBOX 93 바늘: 배치 JSON·L·n0에서 a × n1 지도(# = 이김, . = 웜홀 지나고 짐, 꾹 경계 확인용 n1 4~44)
import numpy as np, sim33, t132c_lay as T, t132c_loc as Lc, t93fix_loc as Q, sys, json
s = json.loads(sys.argv[1]); Q.setl(s); L = int(sys.argv[2]); n0 = int(sys.argv[3])
import os
As = np.arange(int(os.environ.get("A0", 200)), int(os.environ.get("A1", 300)), int(os.environ.get("AS", 3))); N1 = np.arange(4, 45); N2 = np.arange(0, 61, 3); Cs = (0, 6, 14)
A = np.repeat(As, len(N1)); N = np.tile(N1, len(As))
lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, G=T.G, pm=T.PM)
r = sim33.run(lb, 0*A, n0+0*A, A2=A, B2=A+N, maxf=800, trace=True); tr = r['tr']
Xs = np.array([t[0] for t in tr]); Ys = np.array([t[1] for t in tr]); FU = np.array([t[4] for t in tr]); h = np.hypot(Xs-T.X[0], Ys-T.X[1]) < 3
W = np.where(h.any(0), h.argmax(0), -1); ok = np.where(W >= 0)[0]
l = T.lay(fuel=Lc.F, G=T.G, pm=T.PM)
q = np.array([(i, c, n2) for i in ok for c in Cs for n2 in N2]); i = q[:, 0]
rr = sim33.run(l, L+0*i, L+n0+0*i, A2=L+A[i], B2=L+A[i]+N[i], A3=L+W[i]+q[:, 1], B3=L+W[i]+q[:, 1]+q[:, 2], L=L, maxf=L+1500)
w = (rr['res'] == 1) & (rr['warped'] == 1)
win = np.zeros(len(A), bool); win[np.unique(i[w])] = True
idle = np.zeros(len(A), bool); idle[np.unique(i[w & (q[:, 2] == 0)])] = True
rd = sim33.run(l, L+0*A, L+n0+0*A, A2=L+A, B2=L+A+N, L=L, maxf=L+1500); direct = (rd['res'] == 1) & (rd['warped'] == 0)   # D = 웜홀 없이 Goal
fe = FU[np.clip(A+N, 0, len(tr)-1), np.arange(len(A))]   # 떠나기 끝 연료
print('L', L, 'n0', n0, 'n1 4..44  (# win, i idle-win, . warp only, e = tank empty before burn end)')
for a in As:
    m = np.where(A == a)[0]
    s_ = ''.join(('i' if idle[k] else '#') if win[k] else ('.' if W[k] >= 0 else ('D' if direct[k] else ' ')) for k in m)
    emp = N1[fe[m] < 1e-6]; print(a, s_, 'empty@', emp.min() if len(emp) else '-')
