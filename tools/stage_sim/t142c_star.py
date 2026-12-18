# T142c 별 자리: 좋은 승리 표본 궤적이 지나는 비율 0.15~0.35 + 기본 해법 길에서 먼 점 후보 → 별/WIN·별 해법 띠.
# python t142c_star.py <json> L A1 N1 G N2 → 후보 출력
import sys, os, json, numpy as np, sim36, t142c_g as S
l = json.load(open(sys.argv[1])); c0 = list(map(int, sys.argv[2:7])); st = (8, 8, 4, 15, 4)
ax, o = S.lattice(l, st); W = o['res'] == 1; g = S.need2(W); idx = np.argwhere(g)
idx = idx[np.random.default_rng(0).permutation(len(idx))[:500]]; P = np.array([[ax[k][i[k]] for k in range(5)] for i in idx])
H = np.zeros((26, 49)); n = 0
for L in np.unique(P[:, 0]):
    m = P[P[:, 0] == L]; A = L + m[:, 1]; B = A + m[:, 2]
    q = sim36.run(l, A, B, A2=B + m[:, 3], B2=B + m[:, 3] + m[:, 4], L=int(L), maxf=int(L) + 1800, trace=True)
    X = np.array([t[0] for t in q['tr']]); Y = np.array([t[1] for t in q['tr']])
    for e in range(len(m)):
        if q['res'][e] != 1: continue
        hit = np.zeros_like(H, bool); xi = np.clip((X[:, e]/30).astype(int), 0, 48); yi = np.clip((Y[:, e]/30).astype(int), 0, 25); hit[yi, xi] = True; H += hit; n += 1
H /= max(n, 1); _, xy0 = S.tr(l, *c0, maxf=1800)
pts, segs = S.hazards(l); cand = []
for yi in range(1, 25):
    for xi in range(1, 48):
        p = np.array([xi*30 + 15, yi*30 + 15])
        if not float(os.environ.get('HMIN', 0.12)) <= H[yi, xi] <= 0.45: continue
        if float(np.hypot(*(xy0 - p).T).min()) < float(os.environ.get('DMAIN', 70)): continue
        if any(np.hypot(*(p - q_)) < rr + 40 for q_, rr in pts) or any(S.segdist(p, a, b) < 40 for a, b in segs): continue
        cand.append((H[yi, xi], p.tolist()))
print('n', n, 'cands', len(cand), flush=True)
for h, p in sorted(cand, key=lambda t: -t[0])[:int(os.environ.get('NC', 6))]:
    q = dict(l, star=p); o2 = S.lattice(q, st)[1]; W2 = o2['res'] == 1; g2 = S.need2(W2) & o2['got']; ratio = float((W2 & o2['got']).sum()/W2.sum())
    rb = S.robust_best(q, 30, star=True) if g2.any() else None
    print(p, 'pass', round(h, 2), 'star/WIN', round(ratio, 3), rb, flush=True)
