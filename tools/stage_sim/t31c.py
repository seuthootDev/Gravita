# T31 Stage 16 최종 배치 검사: 해법 두 개, 방치, 끝까지 꾹, 얼음 끔·중력 끔, 한 구간 표(A × N), 저연료 WIN.
import numpy as np, sim12 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LAY = dict(ship=(336, 318), v0=(113, 13), fuel=1.5, G=(1056, 192), star=(964, 132),
           planets=[dict(p=(877, 234), cls=1, ab='ice')])
F = 90; LF = 30
BASE = [30, 112]; STAR = [30, 95, 235, 255]
def one(L, T, **kw):
    T = list(T) + [0, 0] if len(T) == 2 else list(T)
    o = S.run(LAY, [T[0]], [T[1]], L=L, A2=np.array([T[2]]), B2=np.array([T[3]]), maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['frost_f'][0])
if __name__ == '__main__':
    print('base ', BASE, one(LF, BASE), ' ice off', one(LF, BASE, ability_on=False))
    print('star ', STAR, one(LF, STAR), ' ice off', one(LF, STAR, ability_on=False))
    print('idle ', one(LF, [0, 0]), ' ice off', one(LF, [0, 0], ability_on=False))
    print('hold all', one(LF, [30, 400]), ' grav off hold all', one(LF, [30, 400], grav=False))
    print('slow N70', one(LF, [30, 100]), ' ice off', one(LF, [30, 100], ability_on=False))
    As = np.arange(0, 400, 2); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel() + LF; N = NN.ravel()
    o = S.run(LAY, A, A+N, L=LF, maxf=LF+1500); W = (o['res'] == 1).reshape(AA.shape); G = o['got'].reshape(AA.shape)
    U = o['used'].reshape(AA.shape)
    oi = S.run(LAY, A, A+N, L=LF, maxf=LF+1500, ability_on=False); Wi = (oi['res'] == 1).reshape(AA.shape)
    og = S.run(LAY, A, A+N, L=LF, maxf=LF+1500, grav=False)
    print('one-seg: wins', int(W.sum()), 'star', int((W & G).sum()), 'ice-off wins', int(Wi.sum()), 'ice-off-only', int((Wi & ~W).sum()),
          'ice-on-only', int((W & ~Wi).sum()), 'grav-off', int((og['res'] == 1).sum()), 'low(<70%)', int((W & (U < 0.7)).sum()))
    for i in (0, 25, 50, 75):
        print('A=%d win lens %s..%s' % (As[i], lens[W[i]].min() if W[i].any() else '-', lens[W[i]].max() if W[i].any() else '-'),
              'ice-off %s..' % (lens[Wi[i]].min() if Wi[i].any() else '-'))
    print('one-seg wins need A <=', int(As[W.any(1)].max()))
