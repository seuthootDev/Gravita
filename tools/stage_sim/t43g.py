# T43 후보 정밀 평가: Goal을 넣고 A(추진 시작) × N(길이) 표를 자기장 켬 / 자기장 끔 / 행성 제거(중력·자기장 끔) / 중력만 끔으로.
# 사용: python t43g.py "<lay dict, G 포함>" [A간격]
import sys, numpy as np, sim12 as S
from t31g import table, runs
CODE = {0: 'TO', 1: 'WIN', 2: 'PL', 4: 'OUT', 8: 'HEAT'}
if __name__ == '__main__':
    lay = eval(sys.argv[1]); step = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    As, lens, o = table(lay, step)
    _, _, om = table(lay, step, ability_on=False)
    _, _, og = table(lay, step, grav=False, ability_on=False)
    _, _, og2 = table(lay, step, grav=False)
    W = o['res'] == 1; Wm = om['res'] == 1
    print('wins on', int(W.sum()), 'mag-off', int(Wm.sum()), 'removed', int((og['res'] == 1).sum()), 'grav-off(mag on)', int((og2['res'] == 1).sum()),
          'low<70%', int((W & (o['used'] < 0.7)).sum()), 'hold-all win A', [int(a) for i, a in enumerate(As) if W[i][-1]])
    for i, a in enumerate(As):
        fails = ''.join(CODE[int(c)][0] for c in o['res'][i][::6])
        print('A=%3d on %s | magoff %s | %s' % (a, runs(lens, W[i]), runs(lens, Wm[i]), fails))
