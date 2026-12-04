# T26 별 자리(느린 쪽): 모든 WIN 궤적 중, 짧게 누른 것(길이 상한 아래)만 지나는 점. 사용: python t26slow.py "<lay>" maxlen "(x0,x1,y0,y1)"
import sys, numpy as np, sim11 as S
lay = eval(sys.argv[1]); mx = int(sys.argv[2]); As = np.arange(0, 200, 10)
F = int(round(lay['fuel']*60)); lens = np.arange(0, int(F*1.3)+60)
AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = S.run(lay, A, A+N, L=0, maxf=900, trace=True); WIN = o['res'] == 1
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
p = lay['planets'][0]['p']; best = []
R = eval(sys.argv[3]) if len(sys.argv) > 3 else (400, 900, 150, 480)
for sx in range(R[0], R[1], 6):
    for sy in range(R[2], R[3], 6):
        if np.hypot(sx-lay['G'][0], sy-lay['G'][1]) < 80 or np.hypot(sx-p[0], sy-p[1]) < 62: continue
        H = ((np.hypot(X-sx, Y-sy) < 34) & alive).any(0) & WIN
        if H.sum() == 0 or N[H].max() > mx: continue
        best.append((int(H.sum()), sx, sy, int(N[H].min()), int(N[H].max()), round(float(o['used'][H].min()), 2), round(float(o['used'][H].max()), 2)))
best.sort(reverse=True)
for b in best[:15]: print(b)
