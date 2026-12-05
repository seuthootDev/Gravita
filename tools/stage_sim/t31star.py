# T31 별 자리 탐색: WIN 계획(A × N)의 궤적이 지나는 점 중 "일부 계획만 지나는" 점을 찾는다.
# 좋은 별 = 별 WIN이 기본 WIN보다 확실히 적고(창이 좁고), 끝까지 꾹(N = 지급량)·저장 기본 해법은 지나지 않는 점.
# 사용: python t31star.py "<lay, G 포함>" <기본 해법 N>
import sys, numpy as np, sim12 as S
lay = eval(sys.argv[1]); NB = int(sys.argv[2]); F = int(round(lay['fuel']*60))
As = np.arange(0, 201, 4); lens = np.arange(0, F+1)
AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = S.run(lay, A, A+N, L=0, maxf=900, trace=True)
win = o['res'] == 1; idx = np.nonzero(win)[0]
X = np.array([t[0] for t in o['tr']])[:, idx]; Y = np.array([t[1] for t in o['tr']])[:, idx]
alive = np.arange(len(X))[:, None] < (o['fr'][idx]-1)[None, :]
p = lay['planets'][0]['p']; G = lay['G']
cands = []
for gx in range(600, 1120, 8):
    for gy in range(60, 470, 8):
        if np.hypot(gx-p[0], gy-p[1]) < 75 or np.hypot(gx-G[0], gy-G[1]) < 70: continue
        hit = (alive & (np.hypot(X-gx, Y-gy) < 16+S.REACH)).any(0)
        if not hit.any(): continue
        hA = A[idx][hit]; hN = N[idx][hit]
        if ((hN == F) | (hN == NB)).any(): continue
        # A마다 별 창 길이(N 개수)
        per = [int((hA == a).sum()) for a in As if (hA == a).any()]
        cands.append((int(hit.sum()), len(per), max(per), gx, gy, int(hN.min()), int(hN.max())))
cands.sort(key=lambda c: (-c[1], -c[2]))
print('base wins', int(win.sum()))
for c in cands[:25]: print('star wins %d  A-count %d  max N-window %d  at (%d,%d)  N %d..%d' % c)
