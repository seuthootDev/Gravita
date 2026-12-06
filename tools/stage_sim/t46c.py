# T46 Stage 24 최종 배치 검사: 해법 두 개, 방치, 끝까지 꾹, 자기장 끔·반사판 끔·행성 제거·중력 끔, 한 구간 표(A × N), 저연료 WIN, 별 창.
import sys, numpy as np, sim12 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LAY = dict(ship=(149, 361), v0=(161, -1), fuel=0.7, G=(1008, 144), star=(1000, 204),
           planets=[dict(p=(880, 238), cls=1, ab='mag', spin=-1)], refl=[dict(p=(652, 358), ang=2.76, len=160.0)])
F = 42; LF = 30
BASE = [40, 76]; STAR = [40, 74]
OFF = (('mag off', dict(ability_on=False)), ('refl off', dict(refl_on=False)), ('removed', dict(grav=False, ability_on=False)), ('grav off', dict(grav=False)))
def one(L, T, **kw):
    o = S.run(LAY, [T[0]], [T[1]], L=L, maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['mag_f'][0]), int(o['bounces'][0])
if __name__ == '__main__':
    if len(sys.argv) > 2: BASE = [int(v) for v in sys.argv[1].split(',')]; STAR = [int(v) for v in sys.argv[2].split(',')]
    for nm, T in (('base', BASE), ('star', STAR), ('idle', [0, 0]), ('short N20', [40, 60]), ('hold A0', [30, 400]), ('late A150', [180, 222])):
        print('%-10s' % nm, T, one(LF, T), ' '.join('%s %s' % (k, one(LF, T, **kw)) for k, kw in OFF))
    As = np.arange(0, 220); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel() + LF; N = NN.ravel()
    run = lambda **kw: S.run(LAY, A, A+N, L=LF, maxf=LF+1800, **kw)
    o = run(); W = (o['res'] == 1).reshape(AA.shape); G = o['got'].reshape(AA.shape); U = o['used'].reshape(AA.shape)
    print('one-seg: wins', int(W.sum()), 'star', int((W & G).sum()), 'low(<70%)', int((W & (U < 0.7)).sum()),
          *['%s wins %d' % (k, int((run(**kw)['res'] == 1).sum())) for k, kw in OFF])
    wa = As[W.any(1)]; print('win A', int(wa.min()), '..', int(wa.max()), 'rows', len(wa), ' hold-all win A', int(W[:, F].sum()), ' star A rows', int((W & G).any(1).sum()))
    for i in range(0, 220, 10):
        w = lens[W[i] & ~G[i]]; g = lens[W[i] & G[i]]
        print('A=+%3d base N %s  star N %s' % (As[i], (int(w.min()), int(w.max()), len(w)) if len(w) else '-', (int(g.min()), int(g.max()), len(g)) if len(g) else '-'))
