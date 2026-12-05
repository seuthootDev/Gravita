# T31 별 자리 탐색 2: 한 구간 WIN 궤적 다발이 좁아(15px) t31star로는 자리가 없다 → 두 구간(먼저 조금 밀고, 서리 속에서 다시 밀어 빠져나옴).
# 별 후보 = 두 구간 WIN이 지나고 한 구간 WIN은 하나도 안 지나는 점. 사용: python t31star2.py "<lay, G 포함>"
import sys, numpy as np, sim12 as S
lay = eval(sys.argv[1]); F = int(round(lay['fuel']*60))
def traj(A, B, A2=None, B2=None):
    o = S.run(lay, A, B, L=0, A2=A2, B2=B2, maxf=900, trace=True)
    idx = np.nonzero(o['res'] == 1)[0]
    X = np.array([t[0] for t in o['tr']])[:, idx]; Y = np.array([t[1] for t in o['tr']])[:, idx]
    alive = np.arange(len(X))[:, None] < (o['fr'][idx]-1)[None, :]
    return idx, X, Y, alive
As = np.arange(0, 201, 4); lens = np.arange(0, F+1)
AA, NN = np.meshgrid(As, lens, indexing='ij'); i1, X1, Y1, al1 = traj(AA.ravel(), AA.ravel()+NN.ravel())
A1 = []; B1 = []; A2 = []; B2 = []
for a in range(0, 121, 8):
    for n1 in range(0, F, 6):
        for a2 in range(a+n1+6, 520, 6):
            A1.append(a); B1.append(a+n1); A2.append(a2); B2.append(a2+F-n1)
A1, B1, A2, B2 = map(np.array, (A1, B1, A2, B2))
i2, X2, Y2, al2 = traj(A1, B1, A2, B2)
print('one-seg wins', len(i1), 'two-seg wins', len(i2), 'of', len(A1))
p = lay['planets'][0]['p']; G = lay['G']; R = 16+S.REACH; out = []
for gx in range(620, 1120, 8):
    for gy in range(60, 470, 8):
        if np.hypot(gx-p[0], gy-p[1]) < 75 or np.hypot(gx-G[0], gy-G[1]) < 70: continue
        if (al1 & (np.hypot(X1-gx, Y1-gy) < R)).any(): continue
        h = (al2 & (np.hypot(X2-gx, Y2-gy) < R)).any(0)
        if h.sum() >= 3: out.append((int(h.sum()), gx, gy, sorted(set(zip(A1[i2][h].tolist(), B1[i2][h].tolist(), A2[i2][h].tolist())))[:4]))
out.sort(key=lambda c: -c[0])
for c in out[:15]: print(c)
