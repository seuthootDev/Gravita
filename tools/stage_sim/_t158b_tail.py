# T158b 층 3 해법의 밀기가 자기꼬리(강화 mag 원 + 물방울) 안인지: 프레임별 inT, 밀기 구간 겹침 비율
import sys, json, math, numpy as np
from t158b_opt import *
o, l, _ = json.load(open(sys.argv[1]))[int(sys.argv[2]) if len(sys.argv) > 2 else 0]
L0, a0, n0 = [int(x) for x in sys.argv[3:6]]
mg = M.__dict__; marg = mg[mg['KF'][4]] if 'KF' in mg else None
print('KF4', mg['KF'][4], marg)
p = [q for q in l['planets'] if q.get('ab') == 'mag' and q.get('strong')][0]; b = M.PLANET[p['cls']][0]; a = math.radians(p['tail']); ux, uy = math.cos(a), math.sin(a)
def inT(x, y):
    tx, ty = x - p['p'][0], y - p['p'][1]; tR = b + marg
    if math.hypot(tx, ty) < tR: return True
    tL = tR + M.MAGTAIL_LEN - M.MAGTAIL_END; tq = min(max((tx*ux + ty*uy)/tL, 0), 1)
    return math.hypot(tx - ux*tq*tL, ty - uy*tq*tL) < tR + (M.MAGTAIL_END - tR)*tq
q, T = xy(l, [L0, a0, n0], 3)
ins = [k for k in range(len(T)) if inT(T[k, 0], T[k, 1])]
print('res', q['res'][0], 'fr', q['fr'][0], 'in-tail frames', (min(ins), max(ins), len(ins)) if ins else None)
pk = range(a0, a0 + n0); print('push frames in tail', sum(1 for k in pk if k < len(T) and inT(T[k, 0], T[k, 1])), '/', n0)
# 층 3 이긴 칸 전체에서 밀기 시작이 꼬리 안인 비율
w, A, N = l3(l); i, j = np.where(w); c = 0
for ii, jj in zip(i, j):
    _, T2 = xy(l, [int(LS[ii]), int(A[jj]), int(N[jj])], 3); k = int(A[jj]); c += k < len(T2) and inT(T2[k, 0], T2[k, 1])
print('wins', len(i), 'push-start in tail', c)
