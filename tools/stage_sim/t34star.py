# T34 별 자리(t33star와 같고 A 0부터): 한 구간 WIN 궤적(A 30..130 × N 전부) 중 일부만 지나는 점. 기본 해법(base)은 안 지나야 한다.
# 사용: python t32star.py "<lay, G 포함>" A_base N_base
import sys, numpy as np, sim12 as S
lay = eval(sys.argv[1]); ab = int(sys.argv[2]); nb = int(sys.argv[3]); F = int(round(lay['fuel']*60))
As = np.arange(0, 131); lens = np.arange(0, F+1)
AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = S.run(lay, A, A+N, L=0, maxf=900, trace=True)
idx = np.nonzero(o['res'] == 1)[0]
X = np.array([t[0] for t in o['tr']])[:, idx]; Y = np.array([t[1] for t in o['tr']])[:, idx]
alive = np.arange(len(X))[:, None] < (o['fr'][idx]-1)[None, :]
bi = np.nonzero((A[idx] == ab) & (N[idx] == nb))[0]; assert len(bi) == 1, 'base not a WIN'
print('wins', len(idx)); R = 16+S.REACH; G = lay['G']; out = []
for gx in range(40, 1120, 8):
    for gy in range(40, 610, 8):
        if any(np.hypot(gx-q['p'][0], gy-q['p'][1]) < 70 for q in lay['planets']) or np.hypot(gx-G[0], gy-G[1]) < 70: continue
        if (gx < 380 and gy < 140) or (gx > 680 and gy > 470): continue
        h = (alive & (np.hypot(X-gx, Y-gy) < R)).any(0)
        if h[bi[0]] or h.sum() < 6 or h.sum() > len(idx)*0.25: continue
        a = A[idx][h]; n = N[idx][h]
        out.append((int(h.sum()), gx, gy, (int(a.min()), int(a.max())), (int(n.min()), int(n.max())), round(float(np.median(o["used"][idx][h])), 2), round(float(np.median(o["peak_heat"][idx][h])), 2)))
out.sort(key=lambda c: -c[0])
for c in out[:25]: print(c)
