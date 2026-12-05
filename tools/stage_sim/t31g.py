# T31 후보 정밀 평가: Goal을 넣고 A(추진 시작) × N(길이) 표를 얼음 켬/끔/중력 끔으로 돌려 A마다 WIN 길이를 출력.
# 사용: python t31g.py "<lay dict, G 포함>" [A간격]
import sys, numpy as np, sim12 as S
CODE = {0: 'TO', 1: 'WIN', 2: 'PL', 4: 'OUT', 8: 'HEAT'}
def table(lay, step=4, Amax=200, **kw):
    F = int(round(lay['fuel']*60)); As = np.arange(0, Amax+1, step); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel(); N = NN.ravel()
    o = S.run(lay, A, A+N, L=0, maxf=1500, **kw)
    sh = AA.shape
    return As, lens, {k: (v.reshape(sh) if hasattr(v, 'reshape') and np.size(v) == A.size else v) for k, v in o.items()}
def runs(lens, m):
    out = []; s = None
    for i, v in enumerate(m):
        if v and s is None: s = lens[i]
        if (not v or i == len(m)-1) and s is not None: out.append((int(s), int(lens[i] if v else lens[i-1]))); s = None
    return out
if __name__ == '__main__':
    lay = eval(sys.argv[1]); step = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    As, lens, o = table(lay, step)
    _, _, oi = table(lay, step, ability_on=False)
    _, _, og = table(lay, step, grav=False)
    W = o['res'] == 1; Wi = oi['res'] == 1
    print('wins on', int(W.sum()), 'ice-off', int(Wi.sum()), 'ice-off-only', int((Wi & ~W).sum()), 'on-only', int((W & ~Wi).sum()),
          'grav-off', int((og['res'] == 1).sum()), 'low<70%', int((W & (o['used'] < 0.7)).sum()))
    for i, a in enumerate(As):
        fails = ''.join(CODE[int(c)][0] for c in o['res'][i][::6])
        print('A=%3d on %s | off %s | %s' % (a, runs(lens, W[i]), runs(lens, Wi[i]), fails))
