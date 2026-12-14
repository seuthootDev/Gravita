# INBOX 93: 별 (x,y)를 먹는 이긴 조작 목록 — (L,n0,a)별 n1 띠, 기본 해법 길의 태양 최근접 거리
import numpy as np, sim33, t93fix_lay, t132c_lay as T, t132c_loc as Lc, sys, collections
sx, sy = float(sys.argv[1]), float(sys.argv[2])
lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, G=T.G, pm=T.PM)
P = np.array([(n0, a, n1) for n0 in (18, 22, 26) for a in range(200, 300, 3) for n1 in range(4, 45)])
r = sim33.run(lb, 0*P[:, 0], P[:, 0], A2=P[:, 1], B2=P[:, 1]+P[:, 2], maxf=800, trace=True); tr = r['tr']
X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr]); h = np.hypot(X-T.X[0], Y-T.X[1]) < 3
W = np.where(h.any(0), h.argmax(0), -1); ok = np.where(W >= 0)[0]
d = np.hypot(X-T.SUN['p'][0], Y-T.SUN['p'][1]); k0 = np.where((P[:, 0] == 22) & (P[:, 1] == 248) & (P[:, 2] == 37))[0][0]
print('base sun dmin', round(float(d[:W[k0], k0].min())))
N2 = np.arange(8, 41, 4); Q = np.array([(i, n2) for i in ok for n2 in N2]); i = Q[:, 0]
ls = T.lay(fuel=Lc.F, G=T.G, pm=T.PM, star=(sx, sy)); D = collections.defaultdict(set)
for L in range(0, 900, 6):
    rr = sim33.run(ls, L+0*i, L+P[i, 0], A2=L+P[i, 1], B2=L+P[i, 1]+P[i, 2], A3=L+W[i]+6, B3=L+W[i]+6+Q[:, 1], L=L, maxf=L+1500)
    for q in np.where((rr['res'] == 1) & (rr['got'] > 0))[0]: D[(L, P[i[q], 0], P[i[q], 1])].add(int(P[i[q], 2]))
best = sorted(D.items(), key=lambda t: -len(t[1]))[:12]
for (L, n0, a), s in best: print(L, n0, a, sorted(s), 'sun dmin', round(float(d[:W[np.where((P[:, 0] == n0) & (P[:, 1] == a) & (P[:, 2] == sorted(s)[len(s)//2]))[0][0]], np.where((P[:, 0] == n0) & (P[:, 1] == a) & (P[:, 2] == sorted(s)[len(s)//2]))[0][0]].min())))
