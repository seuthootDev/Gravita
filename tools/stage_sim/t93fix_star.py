# INBOX 93: 고친 배치 별 자리 — 이긴 궤적(L × n0 a n1 × n2) 표본이 칸을 지나는 비율 0.15~0.35, 기본 해법 길에서 45px 밖
import numpy as np, sim33, t93fix_lay, t132c_lay as T, t132c_loc as Lc, sys
rng = np.random.default_rng(0); l = T.lay(fuel=Lc.F, G=T.G, pm=T.PM)
lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, G=T.G, pm=T.PM)
P = np.array([(n0, a, n1) for n0 in (18, 22, 26) for a in range(200, 300, 3) for n1 in range(4, 45)])
r = sim33.run(lb, 0*P[:, 0], P[:, 0], A2=P[:, 1], B2=P[:, 1]+P[:, 2], maxf=800, trace=True); tr = r['tr']
X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr]); h = np.hypot(X-T.X[0], Y-T.X[1]) < 3
W = np.where(h.any(0), h.argmax(0), -1); ok = np.where(W >= 0)[0]
N2 = np.arange(8, 41, 4); Q = np.array([(i, n2) for i in ok for n2 in N2]); i = Q[:, 0]
wins = []
for L in range(0, 900, 15):
    rr = sim33.run(l, L+0*i, L+P[i, 0], A2=L+P[i, 1], B2=L+P[i, 1]+P[i, 2], A3=L+W[i]+6, B3=L+W[i]+6+Q[:, 1], L=L, maxf=L+1500)
    for q in np.where((rr['res'] == 1) & (rr['warped'] == 1))[0]: wins.append((L, *P[i[q]], W[i[q]], Q[q, 1]))
wins = [wins[k] for k in rng.permutation(len(wins))[:900]]
paths = []
for L, n0, a, n1, w, n2 in wins:
    rr = sim33.run(l, [L], [L+n0], A2=[L+a], B2=[L+a+n1], A3=[L+w+6], B3=[L+w+6+n2], L=L, maxf=L+1500, trace=True)
    paths.append(np.array([(float(t[0][0]), float(t[1][0])) for t in rr['tr']]))
b = list(map(int, sys.argv[1:7]))   # 기본 해법 L n0 a n1 w+c n2
rr = sim33.run(l, [b[0]], [b[0]+b[1]], A2=[b[0]+b[2]], B2=[b[0]+b[2]+b[3]], A3=[b[0]+b[4]], B3=[b[0]+b[4]+b[5]], L=b[0], maxf=b[0]+1500, trace=True)
p0 = np.array([(float(t[0][0]), float(t[1][0])) for t in rr['tr']]); print('base res', rr['res'][0], 'wins sampled', len(paths))
cells = {}
for k, p in enumerate(paths):
    for c in set(zip((p[:, 0]//20).astype(int).tolist(), (p[:, 1]//20).astype(int).tolist())): cells.setdefault(c, set()).add(k)
out = []
for (cx, cy), ks in cells.items():
    x, y = cx*20+10, cy*20+10
    if not (40 < x < 1400 and 40 < y < 716): continue
    frac = sum(1 for k in ks if np.min(np.hypot(paths[k][:, 0]-x, paths[k][:, 1]-y)) < 26) / len(paths)
    dmin = float(np.min(np.hypot(p0[:, 0]-x, p0[:, 1]-y)))
    if 0.08 <= frac <= 0.4 and dmin > 30:
        out.append((round(frac, 2), (x, y), round(dmin)))
out.sort(key=lambda o: -o[0]); print(out[:30])
