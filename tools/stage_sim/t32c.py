# T32 Stage 17 최종 배치 검사: 해법 두 개, 방치, 끝까지 꾹, 화염 끔·중력 끔, 한 바퀴 기다리기, 한 구간 표(A × N), 별 창.
import numpy as np, sim12 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LAY = dict(ship=(428, 196), v0=(160, 0), fuel=0.5, G=(216, 372), star=(360, 396),
           planets=[dict(p=(428, 342), cls=1, ab="fire")])
F = 30; LF = 30
BASE = [40, 68]; STAR = [70, 98]
def one(L, T, **kw):
    o = S.run(LAY, [T[0]], [T[1]], L=L, maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), round(float(o['peak_heat'][0]), 2)
if __name__ == '__main__':
    print('base ', BASE, one(LF, BASE), ' fire off', one(LF, BASE, ability_on=False))
    print('star ', STAR, one(LF, STAR), ' fire off', one(LF, STAR, ability_on=False))
    print('idle ', one(LF, [0, 0]), ' fire off', one(LF, [0, 0], ability_on=False))
    print('hold all', one(LF, [30, 400]), ' grav off hold all', one(LF, [30, 400], grav=False))
    print('short N15', one(LF, [30, 45]), ' fire off', one(LF, [30, 45], ability_on=False))
    print('one lap later A=160 N30', one(LF, [190, 220]), ' fire off', one(LF, [190, 216], ability_on=False))
    As = np.arange(0, 400, 1); lens = np.arange(0, F+3)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel() + LF; N = NN.ravel()
    o = S.run(LAY, A, A+N, L=LF, maxf=LF+1500); W = (o['res'] == 1).reshape(AA.shape); G = o['got'].reshape(AA.shape)
    U = o['used'].reshape(AA.shape)
    oi = S.run(LAY, A, A+N, L=LF, maxf=LF+1500, ability_on=False); Wi = (oi['res'] == 1).reshape(AA.shape)
    og = S.run(LAY, A, A+N, L=LF, maxf=LF+1500, grav=False)
    print('one-seg: wins', int(W.sum()), 'star wins', int((W & G).sum()), 'fire-off wins', int(Wi.sum()), 'fire-off-only', int((Wi & ~W).sum()),
          'fire-on-only', int((W & ~Wi).sum()), 'grav-off', int((og['res'] == 1).sum()), 'low(<70%)', int((W & (U < 0.7)).sum()))
    print('wins need A in', int(As[W.any(1)].min()), '..', int(As[W.any(1)].max()), ' fire-off A rows', sorted(set((As[Wi.any(1)] // 10 * 10).tolist())))
    for i in range(0, 50, 2):
        w = lens[W[i] & ~G[i]]; s = lens[W[i] & G[i]]
        print('A=%2d base %s  star %s' % (As[i], (int(w.min()), int(w.max()), len(w)) if len(w) else '-', (int(s.min()), int(s.max()), len(s)) if len(s) else '-'))
