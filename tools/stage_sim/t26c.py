# T26 Stage 13 최종 배치 검사: 해법 두 개, 방치, 정거장 끔(연료 전부·두 구간)·중력 끔, 창 크기, 저연료 WIN.
import numpy as np, sim11 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 6: 'HAZARD', 7: 'PULSAR'}
LAY = dict(ship=(215, 363), v0=(60, -40), fuel=1.5, G=(1056, 164), star=(890, 94),
           planets=[dict(p=(844, 194), cls=2)], charger=[(409, 234)])
F = 90; LF = 30
def one(L, A, B, lay=LAY, **kw):
    o = S.run(lay, [A], [B], L=L, maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['charge_f'][0])
if __name__ == '__main__':
    import sys
    nb, ns = (int(a) for a in sys.argv[1:3]) if len(sys.argv) > 2 else (108, 97)
    print('base  L30 [30,%d]' % (30+nb), one(LF, 30, 30+nb))
    print('star  L30 [30,%d]' % (30+ns), one(LF, 30, 30+ns))
    print('idle  L30', one(LF, 0, 0))
    print('hold all', one(LF, 30, 400))
    print('no charger full fuel', one(LF, 30, 30+F, charger_on=False), ' no grav full+charge', one(LF, 30, 400, grav=False))
    As = np.arange(0, 400, 2); lens = np.arange(0, int(F*1.3)+60)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel() + LF; N = NN.ravel()
    o = S.run(LAY, A, A+N, L=LF, maxf=LF+1500); W = (o['res'] == 1).reshape(AA.shape); G = o['got'].reshape(AA.shape)
    U = o['used'].reshape(AA.shape)
    for k, kw in (('charger off', dict(charger_on=False)), ('grav off', dict(grav=False))):
        r = S.run(LAY, A, A+N, L=LF, maxf=LF+1500, **kw); print(k, 'wins', int((r['res'] == 1).sum()))
    print('wins base', int((W & ~G).sum()), 'star', int((W & G).sum()), 'low(<70%)', int((W & (U < 0.7)).sum()),
          'star in band', int((W & G & (U <= 0.95)).sum()))
    for i in (0, 20, 50):
        w0 = W[i]; g0 = G[i]
        print('A=%d base lens' % As[i], [int(n) for n in lens[w0 & ~g0]][:3], '..', 'star lens', [int(n) for n in lens[w0 & g0]])
    print('star wins need A<=', int(As[(W & G).any(1)].max()) if (W & G).any() else None)
