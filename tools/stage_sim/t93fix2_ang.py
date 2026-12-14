# INBOX 93: Goal에 들어오는 방향(Goal에서 120px 지점의 각) — 우회 vs 정상, 그리고 우회 길이 지난 칸 지도
import sys, json, numpy as np, sim33, t93fix2_lay as Y, t132c_lay as T, t132c_loc as Lc
Y.setup(None, json.loads(sys.argv[1]) if len(sys.argv) > 1 else {})
l = T.lay(fuel=Lc.F, G=T.G, pm=T.PM); G = np.array(T.G)
def ang_of(r, idx, RR=120):
    tr = r['tr']; X = np.array([t[0] for t in tr]); Y_ = np.array([t[1] for t in tr]); out = []
    for k in idx:
        e = r['fr'][k]; d = np.hypot(X[:e, k]-G[0], Y_[:e, k]-G[1]); j = np.where(d > RR)[0]
        if len(j): j = j[-1]; out.append(int(np.degrees(np.arctan2(Y_[j, k]-G[1], X[j, k]-G[0]))//30*30))
    return out
D = []; cov = np.zeros((19, 36), int)
P = np.array([(n0, a, n1) for n0 in (14, 18, 22, 26, 30) for a in range(150, 320, 4) for n1 in range(2, 50, 3)])
for L1 in (0, 60, 120, 180, 240):
    r = sim33.run(l, L1+0*P[:, 0], L1+P[:, 0], A2=L1+P[:, 1], B2=L1+P[:, 1]+P[:, 2], L=L1, maxf=L1+1500, trace=True)
    idx = np.where((r['res'] == 1) & (r['warped'] == 0))[0]; D += ang_of(r, idx)
    tr = r['tr']; X = np.array([t[0] for t in tr]); Y_ = np.array([t[1] for t in tr])
    for k in idx:
        e = r['fr'][k]; c = np.zeros_like(cov, bool); c[np.clip((Y_[:e, k]//40).astype(int), 0, 18), np.clip((X[:e, k]//40).astype(int), 0, 35)] = True; cov += c
lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, G=T.G, pm=T.PM)
P = np.array([(n0, a, n1) for n0 in (18, 22, 26) for a in range(200, 300, 3) for n1 in range(4, 45)])
r = sim33.run(lb, 0*P[:, 0], P[:, 0], A2=P[:, 1], B2=P[:, 1]+P[:, 2], maxf=800, trace=True); tr = r['tr']
X = np.array([t[0] for t in tr]); Y_ = np.array([t[1] for t in tr]); h = np.hypot(X-T.X[0], Y_-T.X[1]) < 3
Wf = np.where(h.any(0), h.argmax(0), -1); ok = np.where(Wf >= 0)[0]
Q = np.array([(i, n2) for i in ok for n2 in range(0, 61, 4)]); i = Q[:, 0]; W = []
for L in range(0, 300, 60):
    rr = sim33.run(l, L+0*i, L+P[i, 0], A2=L+P[i, 1], B2=L+P[i, 1]+P[i, 2], A3=L+Wf[i]+6, B3=L+Wf[i]+6+Q[:, 1], L=L, maxf=L+1500, trace=True)
    W += ang_of(rr, np.where((rr['res'] == 1) & (rr['warped'] == 1))[0])
from collections import Counter
print('direct', sorted(Counter(D).items())); print('legit', sorted(Counter(W).items()))
for row in cov: print(''.join(' ' if v == 0 else ('.' if v < 20 else ('o' if v < 200 else '#')) for v in row))
