# T47 후보 정밀 평가(Goal 넣음, 1프레임 격자 A × N, 출발 L=0) = t45g.evaluate + 자기장 끔 / 행성 제거(중력·자기장 끔) / 중력만 끔 WIN.
# 출력: WIN, noD(구름 밖 결정 WIN, 0이어야 함), 시작 안, 저연료, 끔 WIN 셋, 별, 방치, A마다 WIN 길이 범위.
# 사용: python t47g.py "<lay, G 포함>" [A 간격]
import sys, numpy as np, sim12 as S
from t45g import evaluate
from t31g import runs
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT'}
if __name__ == '__main__':
    lay = eval(sys.argv[1]); step = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    e = evaluate(lay, step); W, D = e['W'], e['D']; A, N = e['A'], e['N']
    off = {k: (S.run(lay, A, A+N, L=0, maxf=1200, **kw)['res'] == 1) for k, kw in
           (('magoff', dict(ability_on=False)), ('removed', dict(grav=False, ability_on=False)), ('gravoff', dict(grav=False)))}
    print('wins', int(W.sum()), 'noD', int((W & ~D).sum()), 'start-in', int((W & e['s_in']).sum()), 'low', int((W & (e['used'] < 0.7)).sum()),
          ' '.join('%s %d' % (k, int(v.sum())) for k, v in off.items()), 'star', int((W & e['got']).sum()), 'hold', int((W & (N == e['F'])).sum()))
    o = S.run(lay, [0], [0], maxf=1200); print('idle', CODE[int(o['res'][0])], int(o['fr'][0]))
    nA = len(e['As']); Wm = W.reshape(nA, -1); Gm = (W & e['got']).reshape(nA, -1); Mm = off['magoff'].reshape(nA, -1)
    for k in range(0, nA, max(1, nA//30)):
        print('A=%3d win %s  star %s  magoff %s' % (e['As'][k], runs(e['lens'], Wm[k]), runs(e['lens'], Gm[k]), runs(e['lens'], Mm[k])))
