# T47 Stage 25 최종 배치 검사(엔진 좌표·프레임, 출발 LF): 해법 두 개, 방치, 끝까지 꾹, 자기장 끔·행성 제거·중력만 끔,
#  한 구간 표(A × N): WIN, 구름 밖 결정 WIN(noD, 0이어야 함), 시작 안, 저연료, 별, 끔 WIN, A마다 길이 범위·별 길이.
import sys, numpy as np, sim12 as S
from t45g import evaluate
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT'}
LAY = dict(ship=(125, 253), v0=(62, 56), fuel=0.8, G=(984, 336), star=(760, 380),
           planets=[dict(p=(488, 377), cls=1, ab='mag', spin=1)], clouds=[dict(p=(256, 371), r=110.0)])
F = 48; LF = 30
BASE = [90, 130]; STAR = [130, 168]
OFF = (('mag off', dict(ability_on=False)), ('removed', dict(grav=False, ability_on=False)), ('grav off', dict(grav=False)))


def one(T, **kw):
    o = S.run(LAY, [T[0]], [T[1]], L=LF, maxf=LF+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), 'cloud_f', int(o['cloud_f'][0]), 'mag_f', int(o['mag_f'][0])


if __name__ == '__main__':
    if len(sys.argv) > 2: BASE = [int(v) for v in sys.argv[1].split(',')]; STAR = [int(v) for v in sys.argv[2].split(',')]
    for nm, T in (('base', BASE), ('star', STAR), ('idle', [0, 0]), ('hold A0', [LF, LF+F]), ('short', [BASE[0], BASE[0]+30])):
        print('%-8s' % nm, T, one(T), ' | '.join('%s %s' % (k, one(T, **kw)[:2]) for k, kw in OFF))
    lay = dict(LAY, amax=200); e = evaluate(lay, 1)
    W, D, G, U, A, N = e['W'], e['D'], e['got'], e['used'], e['A'], e['N']
    off = {k: int((S.run(lay, A, A+N, L=0, maxf=1200, **kw)['res'] == 1).sum()) for k, kw in OFF}
    print('one-seg (A = 출발 뒤 0..199, N 0..%d): wins %d noD %d start-in %d low(<70%%) %d star %d star&hold %d hold %d' % (
        F, W.sum(), (W & ~D).sum(), (W & e['s_in']).sum(), (W & (U < 0.7)).sum(), (W & G).sum(), (W & G & (N == F)).sum(), (W & (N == F)).sum()), off)
    nA = len(e['As']); Wm = W.reshape(nA, -1); Gm = (W & G).reshape(nA, -1)
    aw = np.nonzero(Wm.any(1))[0]; ag = np.nonzero(Gm.any(1))[0]
    print('WIN A %d..%d, star A %d..%d' % (aw.min(), aw.max(), ag.min(), ag.max()))
    for k in range(0, int(aw.max())+1, 10):
        w = e['lens'][Wm[k]]; g = e['lens'][Gm[k]]
        print('A=+%3d win N %s (%d)  star N %s' % (k, '%d..%d' % (w.min(), w.max()) if len(w) else '-', len(w),
                                                  '%s (%d)' % (g.tolist(), len(g)) if len(g) else '-'))
