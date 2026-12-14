# INBOX 93: 떠나기 n1 끝에 연료가 남는지(꾹 아님) — n0 a 고정, n1마다 끝 연료(초)
import sys, numpy as np, sim33, t93fix2_win as Wn, t132c_lay as T, t132c_loc as Lc
Wn.setup(); n0, a = int(sys.argv[1]), int(sys.argv[2]); N1 = np.arange(4, 60)
lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, G=T.G, pm=T.PM)
r = sim33.run(lb, 0*N1, n0+0*N1, A2=a+0*N1, B2=a+N1, maxf=800, trace=True); FU = np.array([t[4] for t in r['tr']])
print(' '.join(f"{n}:{FU[a+n, k]:.2f}" for k, n in enumerate(N1)))
