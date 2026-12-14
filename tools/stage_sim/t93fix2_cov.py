# INBOX 93 (다)+(라): 우회(웜홀 없이 Goal) 길 vs 정상 WIN 길(웜홀 지남, 출구 밀기 포함) 덮임 — 폭풍(kill만) 자리 고르기
import sys, json, numpy as np, sim33, t93fix2_lay as Y, t132c_lay as T, t132c_loc as Lc
Y.setup(None, json.loads(sys.argv[1]) if len(sys.argv) > 1 else {})
l = T.lay(fuel=Lc.F, G=T.G, pm=T.PM); GS = 10; NX, NY = 144, 76
def paths(r, n):
    tr = r['tr']; X = np.array([t[0] for t in tr]); Y_ = np.array([t[1] for t in tr])
    end = np.where(r['res'] != 0, r['fr'], len(tr)); return X, Y_, end
def cover(X, Y_, end, idx, L):
    out = []
    for k in idx:
        e = min(end[k]-L, len(X)) if False else min(end[k], len(X))
        out.append(np.stack([X[:e, k], Y_[:e, k]], 1))
    return out
D = []; W = []
P = np.array([(n0, a, n1) for n0 in (14, 18, 22, 26, 30) for a in range(150, 320, 4) for n1 in range(2, 50, 3)])
for L1 in (0, 60, 120, 180, 240):
    r = sim33.run(l, L1+0*P[:, 0], L1+P[:, 0], A2=L1+P[:, 1], B2=L1+P[:, 1]+P[:, 2], L=L1, maxf=L1+1500, trace=True)
    X, Y_, end = paths(r, len(P)); D += cover(X, Y_, end, np.where((r['res'] == 1) & (r['warped'] == 0))[0], L1)
# 정상 WIN: 떠나기 길 → 출구 도착 프레임 w → c 6 뒤 n2
lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, G=T.G, pm=T.PM)
P = np.array([(n0, a, n1) for n0 in (18, 22, 26) for a in range(200, 300, 3) for n1 in range(4, 45)])
r = sim33.run(lb, 0*P[:, 0], P[:, 0], A2=P[:, 1], B2=P[:, 1]+P[:, 2], maxf=800, trace=True); tr = r['tr']
X = np.array([t[0] for t in tr]); Y_ = np.array([t[1] for t in tr]); h = np.hypot(X-T.X[0], Y_-T.X[1]) < 3
Wf = np.where(h.any(0), h.argmax(0), -1); ok = np.where(Wf >= 0)[0]
Q = np.array([(i, n2) for i in ok for n2 in range(0, 61, 4)]); i = Q[:, 0]
for L in range(0, 300, 30):
    rr = sim33.run(l, L+0*i, L+P[i, 0], A2=L+P[i, 1], B2=L+P[i, 1]+P[i, 2], A3=L+Wf[i]+6, B3=L+Wf[i]+6+Q[:, 1], L=L, maxf=L+1500, trace=True)
    X2, Y2, end = paths(rr, len(i)); W += cover(X2, Y2, end, np.where((rr['res'] == 1) & (rr['warped'] == 1))[0], L)
print('direct', len(D), 'legit', len(W))
def grid(ps):
    c = np.zeros((NY, NX), int)
    for p in ps:
        g = np.zeros((NY, NX), bool); gx = np.clip((p[:, 0]//GS).astype(int), 0, NX-1); gy = np.clip((p[:, 1]//GS).astype(int), 0, NY-1); g[gy, gx] = True; c += g
    return c
np.save('_t93_D.npy', np.array(D, dtype=object), allow_pickle=True); np.save('_t93_W.npy', np.array(W, dtype=object), allow_pickle=True)
# 폭풍 반경 rr(선체 포함 ≈ r*HB+HULL)마다 자리 후보: 막는 우회 수, 닿는 정상 수
for R in (26, 32, 40):
    rk = R*0.85 + 8; best = []
    for cx in range(40, 1420, 15):
        for cy in range(30, 740, 15):
            dn = sum(1 for p in D if (np.hypot(p[:, 0]-cx, p[:, 1]-cy) < rk+6).any())
            if dn < len(D)*0.3: continue
            wn = sum(1 for p in W if (np.hypot(p[:, 0]-cx, p[:, 1]-cy) < rk+6).any())
            best.append((wn, -dn, cx, cy))
    best.sort(); print('R', R, best[:8], flush=True)
