# T25 Stage 12 최종 배치 검사: 해법 두 개, 방치, 반사판 끔·중력 끔(연료 전부 포함), 창 크기, 저연료 WIN.
import numpy as np, sim11 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 6: 'HAZARD', 7: 'PULSAR'}
LAY = dict(ship=(222, 478), v0=(81, -18), fuel=1.35, G=(432, 192), star=(508, 284),
           planets=[dict(p=(655, 155), cls=0)], refl=[dict(p=(835, 360), ang=1.54, len=200.0)])
F = 81; LF = 30
def one(L, A, B, lay=LAY, **kw):
    o = S.run(lay, [A], [B], L=L, maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['bounces'][0])
if __name__ == '__main__':
    print('base  L30 [30,94]', one(LF, 30, 94))
    print('star  L30 [30,104]', one(LF, 30, 104))
    print('idle  L30', one(LF, 0, 0))
    print('no refl full fuel', one(LF, 30, 30+F, refl_on=False), ' no grav full fuel', one(LF, 30, 30+F, grav=False))
    As = np.arange(0, 600, 2); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel() + LF; N = NN.ravel()
    o = S.run(LAY, A, A+N, L=LF, maxf=LF+1500); W = (o['res'] == 1).reshape(AA.shape); G = o['got'].reshape(AA.shape)
    for k, kw in (('refl off', dict(refl_on=False)), ('grav off', dict(grav=False))):
        r = S.run(LAY, A, A+N, L=LF, maxf=LF+1500, **kw); print(k, 'wins', int((r['res'] == 1).sum()))
    print('wins base', int((W & ~G).sum()), 'star', int((W & G).sum()), 'low(<70%)', int(W[:, lens < 0.7*F].sum()))
    w0 = W[0]; g0 = G[0]
    print('A=0 base lens', [int(n) for n in lens[w0 & ~g0]], 'star lens', [int(n) for n in lens[w0 & g0]])
    print('star wins need A<', int(As[G.any(1) & W.any(1)].max()) if (W & G).any() else None)
