# T18 Stage 10 배치 검사: WIN 창 표(lag 0·1 모두), 방치·이른 점화·중력 끔·웜홀 끔·천체 제거.
import sys, numpy as np, sim10 as S


def lay_of(B, P, G, cls=0, A=(466, 564), off=(34, 34), star=None):
    return dict(ship=(1010, 120), v0=(-200, 0), fuel=0.5, vmax=1100, bh=[(320, 260)], G=G, star=star,
                planets=[dict(p=P, cls=cls)], worm=[dict(p=A, partner=1, off=(0, 0)), dict(p=B, partner=0, off=off)])


def one(lay, A, B, **k):
    o = S.run(lay, [A], [B], maxf=1500, **k)
    return int(o['res'][0]), int(o['fr'][0]), round(float(o['used'][0])*100), round(float(o['peak'][0])), int(o['warped'][0]), bool(o['got'][0])


def windows(lay):
    AA, LL = np.meshgrid(np.arange(0, 230), np.arange(4, 31)); A = AA.ravel(); B = A+LL.ravel()
    r0 = S.run(lay, A, B, maxf=900)['res']; r1 = S.run(lay, A, B, maxf=900, lag=1)['res']
    w = (r0 == 1) & (r1 == 1)
    return A[w], B[w]-A[w]


def report(lay):
    A, Ln = windows(lay)
    print('WIN both-lag count', len(A))
    for a in sorted(set(A.tolist())): print('  start', a, 'lens', sorted(Ln[A == a].tolist()))
    print('idle', one(lay, 0, 0), 'idle lag1', one(lay, 0, 0, lag=1))
    for a in [0, 60, 120, 150]: print('early', a, one(lay, a, a+30))
    print('nograv full fuel', [one(lay, a, a+30, grav=False) for a in (0, 100, 170)])
    print('no BH', [one(dict(lay, bh=[]), a, a+30) for a in (0, 100, 170)])
    print('no planet', [one(dict(lay, planets=[]), a, a+l) for a, l in zip(A[:3], Ln[:3])])
    print('worm off', [one(lay, a, a+l, worm_on=False) for a, l in zip(A[:3], Ln[:3])])


if __name__ == '__main__':
    B = eval(sys.argv[1]); P = eval(sys.argv[2]); G = eval(sys.argv[3]); cls = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    report(lay_of(B, P, G, cls))
