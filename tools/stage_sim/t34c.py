# T34 Stage 19 최종 배치 검사: 해법 두 개, 방치, 짧게/길게/늦게, 얼음 끔·반사판 끔·중력 끔, 한 구간 표(A × N), 별 창.
import sys, numpy as np, sim12 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LAY = dict(ship=(193, 163), v0=(170, -5), fuel=1.2, G=(924, 204), star=(720, 280),
           planets=[dict(p=(614, 269), cls=0, ab='ice')], refl=[dict(p=(471, 155), ang=0.44, len=160.0)])
F = 72; LF = 30
BASE = [86, 152]; STAR = [108, 170]
OFF = (('ice off', dict(ability_on=False)), ('refl off', dict(refl_on=False)), ('grav off', dict(grav=False)))
def one(L, T, **kw):
    o = S.run(LAY, [T[0]], [T[1]], L=L, maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['frost_f'][0]), int(o['bounces'][0])
if __name__ == "__main__":
    if len(sys.argv) > 1: LAY["star"] = tuple(int(v) for v in sys.argv[1].split(","))
    for nm, T in (('base', BASE), ('star', STAR), ('idle', [0, 0]), ('short A40 N50', [70, 120]), ('hold A10', [40, 112]), ('late A100', [130, 202])):
        print('%-14s' % nm, T, one(LF, T), ' '.join('%s %s' % (k, one(LF, T, **kw)) for k, kw in OFF))
    As = np.arange(0, 200); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel() + LF; N = NN.ravel()
    run = lambda **kw: S.run(LAY, A, A+N, L=LF, maxf=LF+1800, **kw)
    o = run(); W = (o['res'] == 1).reshape(AA.shape); G = o['got'].reshape(AA.shape); U = o['used'].reshape(AA.shape)
    Wa = (run(ability_on=False)['res'] == 1).reshape(AA.shape); Wr = (run(refl_on=False)['res'] == 1); Wg = (run(grav=False)['res'] == 1)
    print('one-seg: wins', int(W.sum()), 'star wins', int((W & G).sum()), 'base(no star) wins', int((W & ~G).sum()), 'ice-off wins', int(Wa.sum()), 'ice-off-only', int((Wa & ~W).sum()),
          'ice-on-only', int((W & ~Wa).sum()), 'refl-off', int(Wr.sum()), 'grav-off', int(Wg.sum()), 'low(<70%)', int((W & (U < 0.7)).sum()), 'in 70-95%', int((W & (U <= 0.95) & (U >= 0.7)).sum()))
    print('win A', int(As[W.any(1)].min()), '..', int(As[W.any(1)].max()), ' hold-all win A count', int(W[:, F].sum()))
    print('star A rows', sorted(set(As[(W & G).any(1)].tolist())))
    for i in range(0, 100, 4):
        w = lens[W[i] & ~G[i]]; s = lens[W[i] & G[i]]
        print('A=%3d base %s  star %s' % (As[i], (int(w.min()), int(w.max()), len(w)) if len(w) else '-', (int(s.min()), int(s.max()), len(s)) if len(s) else '-'))
