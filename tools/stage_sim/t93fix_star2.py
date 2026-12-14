# INBOX 93: 별 후보 칸마다 이긴 표본 중 별을 먹는 비율(sim got) · 기본 해법은 못 먹음
import numpy as np, sim33, t93fix_lay, t132c_lay as T, t132c_loc as Lc, sys, time, collections
rng = np.random.default_rng(0); t0 = time.time()
lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, G=T.G, pm=T.PM)
P = np.array([(n0, a, n1) for n0 in (18, 22, 26) for a in range(200, 300, 3) for n1 in range(4, 45)])
r = sim33.run(lb, 0*P[:, 0], P[:, 0], A2=P[:, 1], B2=P[:, 1]+P[:, 2], maxf=800, trace=True); tr = r['tr']
X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr]); h = np.hypot(X-T.X[0], Y-T.X[1]) < 3
W = np.where(h.any(0), h.argmax(0), -1); ok = np.where(W >= 0)[0]
N2 = np.arange(8, 41, 4); Q = np.array([(i, n2) for i in ok for n2 in N2]); i = Q[:, 0]
l = T.lay(fuel=Lc.F, G=T.G, pm=T.PM); byL = {}
for L in range(0, 900, 30):
    rr = sim33.run(l, L+0*i, L+P[i, 0], A2=L+P[i, 1], B2=L+P[i, 1]+P[i, 2], A3=L+W[i]+6, B3=L+W[i]+6+Q[:, 1], L=L, maxf=L+1500)
    q = np.where((rr['res'] == 1) & (rr['warped'] == 1))[0]
    if len(q): byL[L] = q
nw = sum(len(v) for v in byL.values()); b = list(map(int, sys.argv[1:7]))
xs = range(int(sys.argv[7]), int(sys.argv[8]), 20); ys = range(int(sys.argv[9]), int(sys.argv[10]), 20); out = []
for x in xs:
    for y in ys:
        ls = T.lay(fuel=Lc.F, G=T.G, pm=T.PM, star=(float(x), float(y))); got = 0
        for L, q in byL.items():
            ii = i[q]; rr = sim33.run(ls, L+0*ii, L+P[ii, 0], A2=L+P[ii, 1], B2=L+P[ii, 1]+P[ii, 2], A3=L+W[ii]+6, B3=L+W[ii]+6+Q[q, 1], L=L, maxf=L+1500)
            got += int(((rr['res'] == 1) & (rr['got'] > 0)).sum())
        r0 = sim33.run(ls, [b[0]], [b[0]+b[1]], A2=[b[0]+b[2]], B2=[b[0]+b[2]+b[3]], A3=[b[0]+b[4]], B3=[b[0]+b[4]+b[5]], L=b[0], maxf=b[0]+1500)
        if r0['got'][0] == 0 and got: out.append((round(got/nw, 2), (x, y)))
out.sort(key=lambda o: -o[0]); print('wins', nw, 't', round(time.time()-t0)); print([o for o in out if 0.12 <= o[0] <= 0.4][:30])
