# T24 Stage 11 최종 배치 검사: 해법 두 개, 방치, 늘 켜짐/끔, 중력 끔 + 연료 전부, 창 크기.
import numpy as np, sim11 as S
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 6: 'HAZARD', 7: 'PULSAR'}
LAY = dict(ship=(175, 363), v0=(46, -7), fuel=1.5, G=(940, 180), star=(748, 284),
           pulsar=[dict(p=(588, 228), on=1.0, off=1.5, phase=0.0)])
F = 90; PER = 150
def one(L, A, B, lay=LAY, **kw):
    o = S.run(lay, [A], [B], L=L, maxf=L+3000, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['used'][0]), 3), bool(o['got'][0])
if __name__ == '__main__':
    print('base  L96 [96,164]', one(96, 96, 164))
    print('star  L116 [116,196]', one(116, 116, 196))
    print('idle  L96', one(96, 0, 0), ' idle L116', one(116, 0, 0))
    on = dict(LAY, pulsar=[dict(LAY['pulsar'][0], on=2.5, off=0.0)])
    wins = {'on': 0, 'off': 0, 'grav0': 0, 'idle': 0}
    lens = np.arange(0, F+1)
    for L in range(0, PER):
        for k, lay, kw in (('on', on, {}), ('off', LAY, dict(pulsar_on_flag=False)), ('grav0', LAY, dict(grav=False))):
            if k != 'on' and L > 0: continue
            o = S.run(lay, np.full(len(lens), L), L+lens, L=L, maxf=L+1500, **kw); wins[k] += int((o['res'] == 1).sum())
        o = S.run(LAY, [L], [L], L=L, maxf=L+3000); wins['idle'] += int(o['res'][0] == 1)
    print('wins when: always-on', wins['on'], 'always-off', wins['off'], 'gravity off', wins['grav0'], 'idle any L', wins['idle'])
    # 창: 기본(별 없이 WIN) / 별 WIN, 한 주기
    base = star = low = 0; bl = set(); sl = set()
    for L in range(0, PER):
        o = S.run(LAY, np.full(len(lens), L), L+lens, L=L, maxf=L+1500)
        w = o['res'] == 1
        base += int((w & ~o['got']).sum()); star += int((w & o['got']).sum()); low += int((w & (lens < 0.65*F)).sum())
        if w[68] and not o['got'][68]: bl.add(L)
        if w[80] and o['got'][80]: sl.add(L)
    print('per cycle: base wins', base, 'star wins', star, 'wins <65% fuel', low)
    print('len68 base launch L:', min(bl), '-', max(bl), len(bl), ' len80 star launch L:', min(sl), '-', max(sl), len(sl))
    for L in (96, 116):
        o = S.run(LAY, np.full(len(lens), L), L+lens, L=L, maxf=L+1500)
        print('L', L, 'base lens', [int(n) for n in lens[(o['res'] == 1) & ~o['got']]][:1], '..', [int(n) for n in lens[(o['res'] == 1) & ~o['got']]][-1:],
              'star lens', [int(n) for n in lens[(o['res'] == 1) & o['got']]][:1], '..', [int(n) for n in lens[(o['res'] == 1) & o['got']]][-1:])
