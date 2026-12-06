# T46 후보 정밀 평가: Goal을 넣고 A(추진 시작) × N(길이) 표를 켬 / 자기장 끔 / 반사판 끔 / 행성 제거(중력·자기장 끔) / 중력만 끔으로.
#  A마다 WIN 길이 구간(runs), 실패 글자열(켬). 사용: python t46g.py "<lay dict, G 포함>" [A간격] [Amax]
import sys, numpy as np, sim12 as S
from t31g import table, runs
CODE = {0: 'TO', 1: 'WIN', 2: 'PL', 4: 'OUT', 8: 'HEAT'}
if __name__ == '__main__':
    lay = eval(sys.argv[1]); step = int(sys.argv[2]) if len(sys.argv) > 2 else 8; am = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    As, lens, o = table(lay, step, am)
    W = o['res'] == 1; out = {}
    for k, kw in (('magoff', dict(ability_on=False)), ('refloff', dict(refl_on=False)), ('removed', dict(grav=False, ability_on=False)), ('gravoff', dict(grav=False))):
        out[k] = table(lay, step, am, **kw)[2]['res'] == 1
    print('wins', int(W.sum()), ' '.join('%s %d' % (k, int(v.sum())) for k, v in out.items()), 'low<70%', int((W & (o['used'] < 0.7)).sum()),
          'bounced wins', int((W & (o['bounces'] > 0)).sum()), 'idle', CODE[int(o['res'][0][0])])
    for i, a in enumerate(As):
        fails = ''.join(CODE[int(c)][0] for c in o['res'][i][::3])
        print('A=%3d on %s | magoff %s | %s' % (a, runs(lens, W[i]), runs(lens, out['magoff'][i]), fails))
