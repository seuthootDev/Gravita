# T27 Stage 14 최종 배치 검사: 해법 두 개, 방치, 펄서 늘 켜짐/끔·반사판 끔·중력 끔(한 주기 × 길이 전부), 창 표.
# 사용: python t27c.py [map]  (map = L마다 길이별 결과: '#' 기본 WIN, '*' 별 WIN, '.' 실패)
import sys, numpy as np, sim11 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 6: 'HAZARD', 7: 'PULSAR'}
LAY = dict(ship=(247, 386), v0=(108, -14), fuel=1.5, G=(540, 476), star=(844, 404),
           pulsar=[dict(p=(723, 157), on=1.0, off=2.0, phase=0.0)], refl=[dict(p=(934, 211), ang=1.21, len=260.0)])
F = 90; PER = 180
BASE = (140, 140, 218); STAR = (156, 156, 238)
def one(L, A, B, lay=LAY, **kw):
    o = S.run(lay, [A], [B], L=L, maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0]), int(o['bounces'][0])
def grid(lay=LAY, Ls=range(PER), **kw):
    lens = np.arange(0, F+1); W = []; G = []
    for L in Ls:
        o = S.run(lay, np.full(len(lens), L), L+lens, L=L, maxf=L+1500, **kw); W.append(o['res'] == 1); G.append(o['got'])
    return np.array(W), np.array(G), lens
if __name__ == '__main__':
    if len(sys.argv) > 2: BASE = eval(sys.argv[1]); STAR = eval(sys.argv[2])
    print('base', BASE, one(*BASE)); print('star', STAR, one(*STAR))
    print('idle L%d' % BASE[0], one(BASE[0], 0, 0))
    W, G, lens = grid()
    on = dict(LAY, pulsar=[dict(LAY['pulsar'][0], on=3.0, off=0.0)])
    print('wins: always-on', int(grid(on, Ls=[0])[0].sum()), 'pulsar off', int(grid(Ls=[0], pulsar_on_flag=False)[0].sum()),
          'refl off', int(grid(refl_on=False)[0].sum()), 'grav off', int(grid(Ls=[0], grav=False)[0].sum()),
          'idle any L', int(W[:, 0].sum()))
    print('per cycle: base', int((W & ~G).sum()), 'star', int((W & G).sum()), 'low(<70%)', int(W[:, lens < 0.7*F].sum()))
    if 'map' in sys.argv[1:2] or len(sys.argv) == 2:
        for i in range(PER):
            if W[i].any(): print('L%3d ' % i + ''.join('*' if (W[i, j] and G[i, j]) else ('#' if W[i, j] else '.') for j in range(len(lens))))
