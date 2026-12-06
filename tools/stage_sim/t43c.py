# T43 Stage 21 최종 배치 검사: 해법 두 개, 방치, 끝까지 꾹, 자기장 끔·행성 제거·중력 끔, 한 구간 표(A × N), 저연료 WIN, 별 창.
import numpy as np, sim12 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LAY = dict(ship=(84, 312), v0=(89, 12), fuel=1.0, vmax=410.0, G=(1080, 196), star=(944, 264),
           planets=[dict(p=(809, 230), cls=1, ab='mag', spin=1)])
F = 60; LF = 30
BASE = [30, 84]; STAR = [30, 75]
def one(L, T, **kw):
    o = S.run(LAY, [T[0]], [T[1]], L=L, maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['mag_f'][0])
if __name__ == '__main__':
    print('base ', BASE, one(LF, BASE), ' mag off', one(LF, BASE, ability_on=False))
    print('star ', STAR, one(LF, STAR), ' mag off', one(LF, STAR, ability_on=False))
    print('idle ', one(LF, [0, 0]), ' mag off', one(LF, [0, 0], ability_on=False))
    print('hold all', one(LF, [30, 400]), ' mag off', one(LF, [30, 400], ability_on=False), ' removed', one(LF, [30, 400], grav=False, ability_on=False),
          ' grav off', one(LF, [30, 400], grav=False))
    As = np.arange(0, 400, 2); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel() + LF; N = NN.ravel()
    res = {}
    for k, kw in (('on', {}), ('magoff', dict(ability_on=False)), ('removed', dict(grav=False, ability_on=False)), ('gravoff', dict(grav=False))):
        res[k] = S.run(LAY, A, A+N, L=LF, maxf=LF+1500, **kw)
    o = res['on']; W = (o['res'] == 1).reshape(AA.shape); G = o['got'].reshape(AA.shape); U = o['used'].reshape(AA.shape)
    print('one-seg: wins', int(W.sum()), 'star', int((W & G).sum()), 'low(<70%)', int((W & (U < 0.7)).sum()),
          *['%s wins %d' % (k, int((res[k]['res'] == 1).sum())) for k in ('magoff', 'removed', 'gravoff')])
    for i in (0, 50, 100, 199):
        w = lens[W[i]]; g = lens[W[i] & G[i]]
        print('A=+%d win N %s..%s (%d)  star N %s' % (As[i], w.min() if len(w) else '-', w.max() if len(w) else '-', len(w), (g.min(), g.max(), len(g)) if len(g) else '-'))
