# T45 Goal 자리 훑기: Goal 없이 한 번 돌린 궤적으로 후보 Goal마다 WIN(죽기 전에 44px 안)을 센다.
# 기준: 구름 밖 결정만으로 닿는 WIN(noD) 0. 출력 = WIN 수, A마다 WIN 길이 수 중앙값, 끝까지 꾹 WIN 수, 저연료 수.
# 사용: python t45goal.py "<lay>" gx0 gx1 gy0 gy1 간격
import sys, numpy as np, sim12 as S
from t45r import clouded
lay = eval(sys.argv[1]); gx0, gx1, gy0, gy1, st = map(int, sys.argv[2:7]); lay.pop('G', None)
F = int(round(lay['fuel']*60)); As = np.arange(0, lay['amax'], 2); lens = np.arange(0, F+1)
AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = S.run(lay, A, A+N, L=0, maxf=900, trace=True)
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); nf = len(X); i = np.arange(len(A))
end = np.where(o['fr'] > 0, o['fr']-1, nf); alive = np.arange(nf)[:, None] < end[None, :]
C = clouded(lay, X, Y)
D = (C[np.clip(A-1, 0, nf-1), i] & (N > 0)) | (C[np.clip(A+N-1, 0, nf-1), i] & (N > 0) & (N < F))
out = []
for gx in range(gx0, gx1+1, st):
    for gy in range(gy0, gy1+1, st):
        W = (alive & (np.hypot(X-gx, Y-gy) < 26+S.REACH)).any(0)
        if (W & ~D).any(): continue
        Wm = W.reshape(len(As), -1); per = Wm.sum(1)
        out.append((int(W.sum()), int(np.median(per[per > 0])) if (per > 0).any() else 0, int(Wm[:, F].sum()),
                    int((W & (o['used'] < 0.7)).sum()), gx, gy))
out.sort(reverse=True)
for r in out[:15]: print('wins %d  medN %d  hold %d  low %d  G (%d,%d)' % r)
