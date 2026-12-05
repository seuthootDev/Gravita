# T35 Stage 20 최종 배치 검사: 해법 두 개, 방치, 짧게/길게/늦게, 얼음 끔·화염 끔·중력 끔, 한 구간 표(A × N), 기본·별 창.
#  기본 = 출발 직후 밀어 화염을 넘고 서리로 제동(얼음 필요). 별 = 한 박자 늦게 밀어 더 낮게(서리 깊이). 화염을 한 바퀴 더 버티는 늦은 갈래(A 115~135, 창 1~3프레임)는 얼음 없이도 닿는다.
import sys, numpy as np, sim12 as S, t33r as Q
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
LAY = dict(ship=(649, 308), v0=(0, -160), fuel=0.9, G=(84, 300), star=(344, 328),
           planets=[dict(p=(503, 308), cls=1, ab='fire'), dict(p=(189, 334), cls=0, ab='ice')])
F = 54; LF = 30
BASE = [39, 87]; STAR = [41, 88]
OFF = (('ice off', 'ice'), ('fire off', 'fire'), ('grav off', None))
def one(L, T, off=None):
    lay = Q.strip(LAY, off) if off else LAY; kw = dict(grav=False) if off is None and off != 'x' and T is not None and False else {}
    o = S.run(lay, [T[0]], [T[1]], L=L, maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['frost_f'][0]), round(float(o['peak_heat'][0]), 2)
def grav_off(L, T):
    o = S.run(LAY, [T[0]], [T[1]], L=L, maxf=L+3000, grav=False); return CODE[int(o['res'][0])], int(o['fr'][0])
if __name__ == "__main__":
    if len(sys.argv) > 1: LAY["star"] = tuple(int(v) for v in sys.argv[1].split(","))
    for nm, T in (('base', BASE), ('star', STAR), ('idle', [0, 0]), ('early hold', [30, 84]), ('short', [40, 70]), ('late A20', [50, 104]), ('hold A10', [40, 94])):
        print('%-11s' % nm, T, one(LF, T), 'ice off', one(LF, T, 'ice'), 'fire off', one(LF, T, 'fire'), 'grav off', grav_off(LF, T))
    As = np.arange(0, 200); lens = np.arange(0, F+1)
    AA, NN = np.meshgrid(As, lens, indexing='ij'); A = AA.ravel() + LF; N = NN.ravel()
    run = lambda lay, **kw: S.run(lay, A, A+N, L=LF, maxf=LF+2400, **kw)
    o = run(LAY); W = (o['res'] == 1).reshape(AA.shape); G = o['got'].reshape(AA.shape); U = o['used'].reshape(AA.shape)
    Wi = (run(Q.strip(LAY, 'ice'))['res'] == 1).reshape(AA.shape); Wg = (run(LAY, grav=False)['res'] == 1)
    print('one-seg: wins', int(W.sum()), 'star wins', int((W & G).sum()), 'base(no star)', int((W & ~G).sum()), 'ice-off wins', int(Wi.sum()), 'ice-off & star', int((Wi & G).sum()),
          'ice-off base-family', int((Wi & ~G).sum()), 'grav-off', int(Wg.sum()), 'low(<70%)', int((W & (U < 0.7)).sum()), 'in 70-95%', int((W & (U <= 0.95) & (U >= 0.7)).sum()), 'star>95%', int((W & G & (U > 0.95)).sum()))
    print('base A rows', sorted(set(As[(W & ~G).any(1)].tolist())), ' star A rows', sorted(set(As[(W & G).any(1)].tolist())))
    for i in list(range(0, 16)) + list(range(110, 140)):
        w = lens[W[i] & ~G[i]]; s = lens[W[i] & G[i]]
        if len(w) or len(s): print('A=%3d base %s  star %s' % (As[i], w.tolist(), s.tolist()))
