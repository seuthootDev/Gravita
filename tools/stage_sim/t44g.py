# T44 후보 정밀 평가: Goal을 넣고 A(추진 시작) × N(길이) 표를 켬 / R(맞는 행성) 자기장 끔 / X(틀린 행성) 자기장 끔 / 전부 끔 / 제거 / 중력만 끔으로.
# 사용: python t44g.py "<lay dict, G 포함>" <R 번호> [A간격]
import sys, numpy as np, sim12 as S
from t31g import table, runs
from t44r import strip
CODE = {0: 'TO', 1: 'WIN', 2: 'PL', 4: 'OUT', 8: 'HEAT'}
if __name__ == '__main__':
    lay = eval(sys.argv[1]); R = int(sys.argv[2]); X = 1 - R; step = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    As, lens, o = table(lay, step)
    _, _, oR = table(strip(lay, R), step)
    _, _, oX = table(strip(lay, X), step)
    _, _, oa = table(strip(lay, 'all'), step)
    _, _, og = table(lay, step, grav=False, ability_on=False)
    _, _, og2 = table(lay, step, grav=False)
    W = o['res'] == 1; WX = oX['res'] == 1
    print('wins on', int(W.sum()), 'R-off', int((oR['res'] == 1).sum()), 'X-off', int(WX.sum()), 'X-off new', int((WX & ~W).sum()),
          'all-off', int((oa['res'] == 1).sum()), 'removed', int((og['res'] == 1).sum()), 'grav-off', int((og2['res'] == 1).sum()),
          'low<70%', int((W & (o['used'] < 0.7)).sum()), 'hold-all win A', [int(a) for i, a in enumerate(As) if W[i][-1]])
    for i, a in enumerate(As):
        fails = ''.join(CODE[int(c)][0] for c in o['res'][i][::6])
        print('A=%3d on %s | Xoff %s | %s' % (a, runs(lens, W[i]), runs(lens, WX[i]), fails))
