# T70 Stage 40 탐색 1(v2): 왼쪽 아래에서 위로 출발 → 바로 위 지자기 폭풍. 초록(시계) = 오른쪽으로 휨 → 길 입구.
#  보라(반시계) = 왼쪽 맵 밖, 끔 = 위로 맵 밖. L(출발 프레임)마다 무추진 궤적의 폭풍 뒤 방향.
import sys, numpy as np
from sim16 import run
SHIP = (230, 690); GEO = dict(p=(230, 500), r=90.0, flip=3.0, phase=3.0)
LAY = dict(ship=SHIP, v0=(0, -200), fuel=1.0, wb=(0, 0, 1400, 756), geo=[GEO])
if __name__ == '__main__':
    for L in range(0, 360, 15):
        o = run(LAY, [L], [L], L=L, maxf=L+400, trace=True)
        tr = o['tr']; prev = False; out = None
        for f, (x, y, vx, vy, fu) in enumerate(tr):
            inn = np.hypot(x[0]-GEO['p'][0], y[0]-GEO['p'][1]) < GEO['r']
            if prev and not inn: out = (f, round(float(x[0])), round(float(y[0])), round(float(np.degrees(np.arctan2(vy[0], vx[0]))), 1)); break
            prev = inn
        print(L, 'geo_f', int(o['geo_f'][0]), 'out', out, 'res', int(o['res'][0]), int(o['fr'][0]))
