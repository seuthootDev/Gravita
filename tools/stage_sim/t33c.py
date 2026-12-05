# T33 Stage 18 최종 배치 검사: 해법 두 개, 방치, 이르게/늦게, 얼음 끔·화염 끔·중력 끔, 한 구간 표(A × N), 별 창.
import numpy as np, sim12 as S, t33r as R
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LAY = dict(ship=(663, 339), v0=(69, -103), fuel=0.55, G=(606, 444), star=(368, 304),
           planets=[dict(p=(527, 247), cls=1, ab='fire'), dict(p=(877, 215), cls=1, ab='ice')])
F = 33; LF = 30
BASE = [110, 140]; STAR = [96, 126]
def one(L, T, lay=LAY, **kw):
    o = S.run(lay, [T[0]], [T[1]], L=L, maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), round(float(o['peak_heat'][0]), 2), int(o['frost_f'][0])
if __name__ == '__main__':
    NI = R.strip(LAY, 'ice'); NF = R.strip(LAY, 'fire')
    for nm, T in (('base', BASE), ('star', STAR), ('idle', [0, 0]), ('early A20', [50, 83]), ('late A130', [160, 193]), ('short A80 N15', [110, 125])):
        print('%-14s' % nm, T, one(LF, T), ' ice off', one(LF, T, NI), ' fire off', one(LF, T, NF), ' grav off', one(LF, T, grav=False))
    As = np.arange(0, 400); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel() + LF; N = NN.ravel()
    run = lambda lay, **kw: S.run(lay, A, A+N, L=LF, maxf=LF+1800, **kw)
    o = run(LAY); W = (o['res'] == 1).reshape(AA.shape); G = o['got'].reshape(AA.shape); U = o['used'].reshape(AA.shape)
    Wi = (run(NI)['res'] == 1).reshape(AA.shape); Wf = (run(NF)['res'] == 1).reshape(AA.shape); Wg = (run(LAY, grav=False)['res'] == 1)
    print('one-seg: wins', int(W.sum()), 'star wins', int((W & G).sum()), 'ice-off-only', int((Wi & ~W).sum()), 'fire-off-only', int((Wf & ~W).sum()),
          'ice-on-only', int((W & ~Wi).sum()), 'fire-on-only', int((W & ~Wf).sum()), 'grav-off', int(Wg.sum()), 'low(<70%)', int((W & (U < 0.7)).sum()))
    print('win A', int(As[W.any(1)].min()), '..', int(As[W.any(1)].max()), ' hold-all win A rows', [int(a) for a in As[W[:, F]]][:3], '..', [int(a) for a in As[W[:, F]]][-3:], 'count', int(W[:, F].sum()))
    print('star A rows', sorted(set(As[(W & G).any(1)].tolist())), ' ice-off-only A', sorted(set((As[(Wi & ~W).any(1)] // 10 * 10).tolist())), ' fire-off-only A', sorted(set((As[(Wf & ~W).any(1)] // 10 * 10).tolist())))
    for i in range(40, 120, 4):
        w = lens[W[i] & ~G[i]]; s = lens[W[i] & G[i]]
        print('A=%3d base %s  star %s' % (As[i], (int(w.min()), int(w.max()), len(w)) if len(w) else '-', (int(s.min()), int(s.max()), len(s)) if len(s) else '-'))
