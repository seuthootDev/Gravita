# T26 별 자리 탐색: 연료 70~95% WIN 궤적(A × 길이) 중 일부(8~45%)만 지나는 점. 사용: python t26star.py "<lay>" "(A0,A1,step)"
import sys, numpy as np, sim11 as S
lay = eval(sys.argv[1]); As = np.arange(*eval(sys.argv[2]))
F = int(round(lay['fuel']*60)); lens = np.arange(0, int(F*1.3)+20)
AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
o = S.run(lay, A, A+N, L=0, maxf=900, trace=True)
WIN = (o['res'] == 1) & (o['used'] >= 0.7) & (o['used'] <= 0.95); print('wins', int(WIN.sum()), 'of', len(A))
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
alive = np.arange(len(X))[:, None] < np.where(o['fr'] > 0, o['fr']-1, len(X))[None, :]
best = []; p = lay['planets'][0]['p']
for sx in range(240, 1000, 12):
    for sy in range(60, 560, 12):
        if np.hypot(sx-lay['G'][0], sy-lay['G'][1]) < 90 or np.hypot(sx-p[0], sy-p[1]) < 70: continue
        if any(np.hypot(sx-c[0], sy-c[1]) < 60 for c in lay['charger']): continue
        H = ((np.hypot(X-sx, Y-sy) < 34) & alive).any(0) & WIN
        frac = H.sum() / max(WIN.sum(), 1)
        if 0.08 < frac < 0.45:
            Hl = H.reshape(AA.shape); Wl = WIN.reshape(AA.shape)
            nb = lens[(Wl & ~Hl).any(0)]; ns = lens[Hl.any(0)]
            best.append((round(frac, 2), int(H.sum()), sx, sy, (int(nb.min()), int(nb.max())) if len(nb) else None, (int(ns.min()), int(ns.max()))))
best.sort(key=lambda b: abs(b[0]-0.25))
for b in best[:30]: print(b)
