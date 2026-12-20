# 잇기 평가: 퍼즐 격자(t142i_g lattice) 위 이긴 칸(웜홀 입구 = 임시 Goal) 중 전체 배치(t142j_lay)에서 Goal 비율, 실패 사유, 피날레 τ.
import sys, os, json, numpy as np, sim37, t142i_g as g, t142j_lay as LY, copy
g.W_ = 2160; g.PER = 720
st = tuple(int(x) for x in os.environ.get('ST', '12,10,3,20,3').split(','))
os.environ['GMIN0'] = str(max(0, LY.REF[3] - 60)); os.environ['GMAX'] = str(LY.REF[3] + 60)
pz = copy.deepcopy(LY._l)
ax, o = g.lattice(pz, st); P = o['res'] == 1
lay = LY.base(**json.loads(os.environ.get('KW', '{}')))
ax2, o2 = g.lattice(lay, st, ax=ax); R = o2['res']
print('puzzle wins', int(P.sum()), 'full wins', int((R == 1).sum()), 'of puzzle wins -> Goal', round(float((R[P] == 1).mean()), 3), 'full wins outside puzzle wins', int(((R == 1) & ~P).sum()))
u, c = np.unique(R[P], return_counts=True); print('res on puzzle wins', dict(zip(u.tolist(), c.tolist())))
print('L window full', round(float((R == 1).any(axis=(1, 2, 3, 4)).mean()), 3))
