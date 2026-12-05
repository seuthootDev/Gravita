# T28 Stage 15 별 자리 탐색: 정상 WIN 궤적(출발 L30, A 6 간격 × N 1 간격)이 지나는 점마다 "별 창"(그 점을 지나는 WIN)과 "기본 창"(안 지나는 WIN)을 센다.
# 좋은 별 = 끝까지 꾹(N 최대)은 안 지나고, A마다 별 창이 짧은 N 쪽에 좁게(2~10) 있고, 기본 창이 넓게 남는다. 사용: python t28star.py "<lay>"
import sys, numpy as np, sim11 as S
lay = eval(sys.argv[1]); F = int(round(lay['fuel']*60)); LF = 30; R = 16 + S.REACH
As = np.arange(0, 200, 6); Ns = np.arange(80, int(F*1.4)+60)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); A = AA.ravel()+LF; N = NN.ravel()
o = S.run(lay, A, A+N, L=LF, maxf=LF+700, trace=True); w = o['res'] == 1
X = np.array([t[0] for t in o['tr']])[:, w]; Y = np.array([t[1] for t in o['tr']])[:, w]; Aw = AA.ravel()[w]; Nw = N[w]
p = lay['planets'][0]['p']; out = []
for sx in range(420, 1100, 12):
    for sy in range(50, 470, 12):
        if np.hypot(sx-p[0], sy-p[1]) < 110 or np.hypot(sx-lay['G'][0], sy-lay['G'][1]) < 90: continue
        hit = (np.hypot(X-sx, Y-sy) < R).any(0)
        if not hit.any() or hit[Nw == Nw.max()].any(): continue
        nA = len(np.unique(Aw[hit])); per = [hit[Aw == a].sum() for a in np.unique(Aw[hit])]
        nb = [(~hit[Aw == a]).sum() for a in np.unique(Aw)]
        if nA >= 8 and np.median(per) <= 14:
            out.append((nA, float(np.median(per)), int(min(nb)), sx, sy, int(Nw[hit].min()), int(Nw[hit].max())))
out.sort(key=lambda r: (-r[0], -r[1]))
for r in out[:15]: print(r)
print('n', len(out))
