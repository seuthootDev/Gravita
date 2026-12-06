# T44 Stage 22 최종 배치 검사: 해법 두 개, 방치, 끝까지 꾹, 행성별 자기장 끔·전부 끔·제거·중력 끔, A × N 표, 저연료 WIN, 별 창.
import sys, numpy as np, sim12 as S
from t44r import strip
from t31g import runs
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LAY = dict(ship=(127, 391), v0=(57, -12), fuel=1.5, vmax=410.0, G=(720, 218), star=(624, 228),
           planets=[dict(p=(518, 165), cls=2, ab='mag', spin=-1), dict(p=(506, 397), cls=0, ab='mag', spin=1)])
R = 1; F = 90; LF = 30
BASE = [46, 126]; STAR = [94, 166]
if len(sys.argv) > 1: LAY['star'] = eval(sys.argv[1])
def one(L, T, lay=LAY, **kw):
    o = S.run(lay, [T[0]], [T[1]], L=L, maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['mag_f'][0])
if __name__ == '__main__':
    for nm, T in (('base', BASE), ('star', STAR), ('idle', [0, 0]), ('hold all', [LF, LF+400])):
        print(nm, T, one(LF, T), '| R off', one(LF, T, strip(LAY, R)), '| X off', one(LF, T, strip(LAY, 1-R)),
              '| all off', one(LF, T, strip(LAY, 'all')), '| removed', one(LF, T, grav=False, ability_on=False), '| grav off', one(LF, T, grav=False))
    As = np.arange(0, 200, 2); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel() + LF; N = NN.ravel()
    res = {}
    for k, ly, kw in (('on', LAY, {}), ('Roff', strip(LAY, R), {}), ('Xoff', strip(LAY, 1-R), {}), ('alloff', strip(LAY, 'all'), {}),
                      ('removed', LAY, dict(grav=False, ability_on=False)), ('gravoff', LAY, dict(grav=False))):
        res[k] = S.run(ly, A, A+N, L=LF, maxf=LF+1500, **kw)
    o = res['on']; W = (o['res'] == 1).reshape(AA.shape); G = o['got'].reshape(AA.shape); U = o['used'].reshape(AA.shape)
    WX = (res['Xoff']['res'] == 1).reshape(AA.shape)
    print('one-seg: wins', int(W.sum()), 'star', int((W & G).sum()), 'low(<70%)', int((W & (U < 0.7)).sum()), 'Xoff new', int((WX & ~W).sum()),
          *['%s wins %d' % (k, int((res[k]['res'] == 1).sum())) for k in ('Roff', 'alloff', 'removed', 'gravoff')])
    for i in range(0, len(As), 4):
        if W[i].any() or (W[i] & G[i]).any():
            print('A=+%3d win %s  star %s' % (As[i], runs(lens, W[i]), runs(lens, W[i] & G[i])))
