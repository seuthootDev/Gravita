# T49: 정밀 평가의 WIN 조합에서 둘째 추진 시작 순간의 우주선 위치·방향 분포(같은 자리면 "어디서 미나"가 한 문장).
#  사용: python t49pos.py "<lay with G>" sa dstep n2step
import sys, numpy as np, sim12 as S
sys.argv = [sys.argv[0], sys.argv[1], 'none'] + sys.argv[2:]
exec(open('t49g.py', encoding='utf-8').read().split("if mode == 'off'")[0])
W = wins(lay, R); r = R[W]
o = S.run(lay, r[:, 0], r[:, 0]+r[:, 1], A2=r[:, 2], B2=r[:, 3], maxf=MAXF, trace=True)
X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); VX = np.array([t[2] for t in o['tr']]); VY = np.array([t[3] for t in o['tr']])
k = np.arange(len(r)); f = r[:, 2]
px, py = X[f-1, k], Y[f-1, k]; hd = np.degrees(np.arctan2(VY[f-1, k], VX[f-1, k]))
print('wins', len(r), 'flight frames', o['fr'].min(), '..', o['fr'].max())
H, xe, ye = np.histogram2d(px, py, bins=[np.arange(900, 1700, 40), np.arange(0, 760, 40)])
for i, j in zip(*np.nonzero(H)):
    m = (px >= xe[i]) & (px < xe[i+1]) & (py >= ye[j]) & (py < ye[j+1])
    print('push at (%4d..%4d, %3d..%3d): %4d wins  heading %4.0f..%4.0f deg  plans1 %d' % (xe[i], xe[i+1], ye[j], ye[j+1], H[i, j], hd[m].min(), hd[m].max(), len(set(r[m, 4].tolist()))))
