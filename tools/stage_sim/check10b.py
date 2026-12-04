# T18 Stage 10 (웜홀 먼저) 검사: 출발 → 웜홀 A → B(오른쪽 위)에서 왼쪽으로 → 블랙홀 근점 점화 → 행성 아래 → Goal (Stage 9 흐름).
import sys, numpy as np, sim10 as S
def lay_of(ship=(1080,300), A=(800,300), B=(1058,120), off=(-48,0), G=(980,420), P=(480,460), cls=1, star=None, fuel=0.5):
    return dict(ship=ship, v0=(-200,0), fuel=fuel, vmax=1100, bh=[(320,260)], G=G, star=star,
                planets=[dict(p=P, cls=cls)], worm=[dict(p=A, partner=1, off=off), dict(p=B, partner=0, off=off)])
def one(lay, A, B, **k):
    o = S.run(lay, [A], [B], maxf=1500, **k)
    return int(o['res'][0]), int(o['fr'][0]), round(float(o['used'][0])*100), round(float(o['peak'][0])), int(o['warped'][0]), bool(o['got'][0])
def windows(lay, amax=420):
    AA, LL = np.meshgrid(np.arange(0, amax), np.arange(4, int(lay['fuel']*60)+1)); A = AA.ravel(); B = A+LL.ravel()
    r0 = S.run(lay, A, B, maxf=1000)['res']; r1 = S.run(lay, A, B, maxf=1000, lag=1)['res']
    w = (r0 == 1) & (r1 == 1); return A[w], B[w]-A[w]
def report(lay):
    A, Ln = windows(lay)
    print('WIN both-lag', len(A))
    for a in sorted(set(A.tolist())): print('  start', a, 'lens', min(Ln[A==a]), '-', max(Ln[A==a]), len(Ln[A==a]))
    print('idle', one(lay, 0, 0), one(lay, 0, 0, lag=1))
    print('worm off', max((one(lay, a, a+30, worm_on=False)[0]==1) for a in range(0,420,2)))
    print('nograv any win', max((one(lay, a, a+30, grav=False)[0]==1) for a in range(0,420,5)))
    print('no BH any win', max((one(dict(lay,bh=[]), a, a+30)[0]==1) for a in range(0,420,5)))
    print('no planet', [one(dict(lay,planets=[]), a, a+l) for a, l in zip(A[:2], Ln[:2])])
if __name__ == '__main__':
    kw = eval('dict(%s)' % (sys.argv[1] if len(sys.argv) > 1 else ''))
    report(lay_of(**kw))
