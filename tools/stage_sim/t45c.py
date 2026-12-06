# T45 Stage 23 최종 배치 검사(엔진 좌표·프레임, 출발 LF): 해법 두 개, 방치, 끝까지 꾹, 중력 끔(= 행성 제거, 구름은 물리 없음),
#  한 구간 표(A × N): WIN, 결정이 구름 안 아닌 WIN(0이어야 함), 저연료, 별, A마다 길이 범위, 별 창.
import numpy as np, sim12 as S
from t45g import evaluate
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT'}
LAY = dict(ship=(306, 419), v0=(78, 5), fuel=1.2, G=(752, 136), star=(720, 380),
           planets=[dict(p=(626, 259), cls=1)], clouds=[dict(p=(477, 427), r=110.0)])
F = 72; LF = 30
BASE = [90, 146]; STAR = [50, 114]


def one(T, **kw):
    o = S.run(LAY, [T[0]], [T[1]], L=LF, maxf=LF+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), 'cloud_f', int(o['cloud_f'][0])


if __name__ == '__main__':
    print('base ', BASE, one(BASE), ' grav off', one(BASE, grav=False))
    print('star ', STAR, one(STAR), ' grav off', one(STAR, grav=False))
    print('idle ', one([0, 0]), ' hold all at launch', one([LF, LF+F]), ' grav off', one([LF, LF+F], grav=False))
    lay = dict(LAY, amax=200); e = evaluate(lay, 1)
    W, D, G, U = e['W'], e['D'], e['got'], e['used']
    print('one-seg (A = 출발 뒤 0..199, N 0..72): wins', int(W.sum()), 'noD', int((W & ~D).sum()), 'start-in', int((W & e['s_in']).sum()),
          'low(<70%)', int((W & (U < 0.7)).sum()), 'star', int((W & G).sum()), 'star&hold', int((W & G & (e['N'] == F)).sum()),
          'gravoff wins', int(e['gw'].sum()))
    nA = len(e['As']); Wm = W.reshape(nA, -1); Gm = (W & G).reshape(nA, -1)
    aw = np.nonzero(Wm.any(1))[0]; ag = np.nonzero(Gm.any(1))[0]
    print('WIN A %d..%d, star A %d..%d' % (aw.min(), aw.max(), ag.min(), ag.max()))
    for k in range(0, int(aw.max())+1, 10):
        w = e['lens'][Wm[k]]; g = e['lens'][Gm[k]]
        print('A=+%3d win N %s (%d)  star N %s' % (k, '%d..%d' % (w.min(), w.max()) if len(w) else '-', len(w),
                                                  '%d..%d (%d)' % (g.min(), g.max(), len(g)) if len(g) else '-'))
