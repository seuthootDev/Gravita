# T47 별 자리 탐색 = t46star + 별 WIN 비율 상한(기본 WIN의 frac 이하 → 별 창이 기본보다 좁다). 기본 해법 (A 10, N NB)는 안 지나야 한다.
# 사용: python t47star.py "<lay, G 포함>" <기본 N> [frac 0.3]
import sys, numpy as np, sim12 as S
lay = eval(sys.argv[1]); NB = int(sys.argv[2]); frac = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3; F = int(round(lay['fuel']*60))
As = np.array(sorted(set(range(0, lay.get('amax', 200), 4)) | {10})); lens = np.arange(0, F+1)
AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = S.run(lay, A, A+N, L=0, maxf=1000, trace=True)
win = o['res'] == 1; idx = np.nonzero(win)[0]
X = np.array([t[0] for t in o['tr']])[:, idx]; Y = np.array([t[1] for t in o['tr']])[:, idx]
alive = np.arange(len(X))[:, None] < (o['fr'][idx]-1)[None, :]
G = lay['G']; P = [p['p'] for p in lay['planets']]; cands = []
for gx in range(400, 1120, 8):
    for gy in range(60, 590, 8):
        if (gx > 660 and gy > 450) or min(np.hypot(gx-p[0], gy-p[1]) for p in P) < 75 or np.hypot(gx-G[0], gy-G[1]) < 56: continue
        hit = (alive & (np.hypot(X-gx, Y-gy) < 16+S.REACH)).any(0)
        if not hit.any() or hit.sum() > frac*len(idx): continue
        hA = A[idx][hit]; hN = N[idx][hit]
        if ((hA == 10) & (hN == NB)).any(): continue
        per = [int((hA == a).sum()) for a in As if (hA == a).any()]
        cands.append((len(per), int(hit.sum()), max(per), gx, gy, int(hN.min()), int(hN.max()), int((hN == F).sum())))
cands.sort(key=lambda c: (-c[0], -c[1]))
print('base wins', len(idx))
for c in cands[:25]: print('A-count %d  star wins %d  max N-window %d  at (%d,%d)  N %d..%d  hold-all hits %d' % c)
