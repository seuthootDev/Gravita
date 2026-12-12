# T120e Stage 80 전체 배치(퍼즐 KEY(기본 e27n) + 피날레, t120ef.full) 한 입력 결과.  사용: python t120esol.py L A N [item]   (item = laser → 레이저 능력 무효)
#  env SX SY(별, 기본 756 612)
import os, sys, json, numpy as np
import sim31 as S, t120ef as F
lay = F.full(dict(F.D[os.environ.get('KEY', 'e27n')], star=[float(os.environ.get('SX', 756)), float(os.environ.get('SY', 612))]))
a = sys.argv[1:]
if a[0] == 'idle':
    for L in range(0, 480, 20):
        o = S.run(lay, [0], [0], L=L, maxf=L + 3000); print(L, int(o['res'][0]), int(o['fr'][0]) - L, end=' | ')
    print(); sys.exit()
L, A, N = [int(x) for x in a[:3]]
if len(a) > 3: lay = dict(lay, turret=[dict(t, item='ability_off') if t['kind'] == 'laser' else t for t in lay['turret']])
o = S.run(lay, [L + A], [L + A + N], L=L, maxf=L + 3000)
print('res', int(o['res'][0]), 'fr', int(o['fr'][0]), 'flight', int(o['fr'][0]) - L, 'fuel_left', round(float(o['fuel'][0]), 3), 'ratio', round(float(o['fuel'][0])/lay['fuel'], 2),
      'star', bool(o['got'][0]), 'resc', bool(o['resc'][0]), 'fin', int(o['fin_f'][0]))
