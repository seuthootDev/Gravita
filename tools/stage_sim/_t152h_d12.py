# 별 (D) 전수: (a1, N1, a2abs) 격자 승리 → 별 자리마다 별 칸(승리+별 십자 띠 ≥ BT) · 기본 칸(승리 띠 ≥ BT, 별 안 먹음) 있는지.
import json, math, sys, time, numpy as np, t152h_g as h, t152c_g as g, t152h_fast as F
from scipy.spatial import cKDTree
o, l, S = json.load(open('t152h_b7.json'))[0]; SOL = [1956, 12, 17, 50, 40]; SR = float(F.M.STAR_R); t0 = time.time(); BT = int(sys.argv[1]) if len(sys.argv) > 1 else 6
A1 = np.arange(0, 41); N1 = np.arange(6, 31); A2 = np.arange(50, 111)
M = np.stack([x.ravel() for x in np.meshgrid(A1, N1, A2, indexing='ij')], 1); G_ = M[:, 2] - M[:, 0] - M[:, 1]; okg = G_ >= 0
q = F.run(l, SOL[0], M[:, 0], M[:, 1], np.maximum(G_, 0), SOL[4], maxf=1000); w = ((q['res'] == 1) & okg).reshape(len(A1), len(N1), len(A2)); print('grid', w.sum(), round(time.time() - t0), flush=True)
def runlen(m):  # 축마다 칸이 든 연속 길이(±9 창으로 자름)
    out = []
    for ax in range(3):
        mm = np.moveaxis(m, ax, -1); L = np.zeros(mm.shape, int); n = mm.shape[-1]
        f = np.zeros(mm.shape, int); b = np.zeros(mm.shape, int)
        for i in range(n): f[..., i] = (f[..., i-1] + 1 if i else 1) * mm[..., i]
        for i in range(n-1, -1, -1): b[..., i] = (b[..., i+1] + 1 if i < n-1 else 1) * mm[..., i]
        out.append(np.moveaxis(np.minimum(f, 10) + np.minimum(b, 10) - 1, -1, ax))
    return np.minimum(np.minimum(out[0], out[1]), out[2])
wr = runlen(w); print('robust win cells', int((wr >= BT).sum()), flush=True)
I = np.where(w.ravel())[0]; z = F.run(l, SOL[0], M[I, 0], M[I, 1], G_[I], SOL[4], maxf=1000, trace=True)
tx = np.array([t[0] for t in z['tr']]); ty = np.array([t[1] for t in z['tr']]); fr = z['fr']
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [w_['p'] for w_ in l['worm']] + [l['G']]
P = np.array([(x, y) for x in np.arange(40, 1560, 8.) for y in np.arange(30, 726, 8.) if min(math.dist((x, y), o_) for o_ in ob) >= 70])
T = cKDTree(P); got = np.zeros((len(P), len(I)), bool); near = np.zeros((len(P), len(I)), bool)
for e in range(len(I)):
    pts = np.stack([tx[:fr[e], e], ty[:fr[e], e]], 1)
    for lst in T.query_ball_point(pts[::2], SR - 6): got[lst, e] = True
    for lst in T.query_ball_point(pts, SR + 4): near[lst, e] = True
print('traced', len(I), round(time.time() - t0), flush=True)
V = np.concatenate([g.wins(X, h.Wn(l, X)[0]) for sd in (3, 7, 11, 19) for X in [h.X_(l, m=1000, seed=sd, step=12)]]); zz = F.run(l, *[V[:, i] for i in range(5)], maxf=1000, trace=True)
TW = np.zeros((len(P), len(V)), bool); ZX = np.array([t[0] for t in zz['tr']]); ZY = np.array([t[1] for t in zz['tr']])
for e in range(len(V)):
    pts = np.stack([ZX[:zz['fr'][e], e], ZY[:zz['fr'][e], e]], 1)
    for lst in T.query_ball_point(pts, SR): TW[lst, e] = True
sw = TW.mean(1); out = []
for pi in np.where((sw >= .55) & (sw <= .85) & got.any(1))[0]:
    G = np.zeros(w.size, bool); G[I[got[pi]]] = True; G = G.reshape(w.shape); gr = runlen(G)
    sc = np.argwhere(gr >= BT)
    if not len(sc): continue
    Nr = np.zeros(w.size, bool); Nr[I[near[pi]]] = True; base = (wr >= BT) & ~Nr.reshape(w.shape); bc = np.argwhere(base)
    if not len(bc): continue
    s = sc[np.argmax(gr[tuple(sc.T)])]; d = np.abs(bc - s).sum(1); b = bc[np.argmin(d)]
    out.append((int(gr[tuple(s)]), round(float(sw[pi]), 3), P[pi].tolist(), [int(A1[s[0]]), int(N1[s[1]]), int(A2[s[2]])], [int(A1[b[0]]), int(N1[b[1]]), int(A2[b[2]])], int(wr[tuple(b)])))
out.sort(key=lambda t: (-min(t[0], t[5]), abs(t[1] - .7))); print('n', len(out), round(time.time() - t0)); [print(o_) for o_ in out[:25]]; json.dump(out[:60], open('_t152h_d12.json', 'w'))
