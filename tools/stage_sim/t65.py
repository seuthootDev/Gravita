# T65 테스트 씬(scenes/tests/objects/T65_GeoStorm.tscn)의 시뮬 결과(sim16). 엔진 ReplayRunner OBJ 줄과 결과·프레임이 같아야 한다.
# 프레임 비교: Goal WIN = 시뮬 fr, MAP_OUT = fr − 1.
# 배치: 중력 없음. 우주선 (110,324)·(210,0) 직진 → 지자기 폭풍 (420,324) r 100, 반주기 3초(0~179 시계, 180~359 반시계).
#   초록(시계) 위상에 지나면 아래로 휘어 Goal (513,480) / 보라(반시계) 위상이면 위로 휘어 맵 밖 /
#   한 주기(360) 늦게 출발 = 초록과 같은 길 / 통과 중 뒤집힘(L 100: 들어간 뒤 frame 180에 반시계) = 조금 내려갔다 오른쪽 위 맵 밖 /
#   능력 무효 = 직진, 오른쪽 장식 오로라(decor, (850,324))를 지나도 영향 없음 → 오른쪽 맵 밖.
import numpy as np
from sim16 import run
CODE = {0: 'TIMEOUT', 1: 'WIN', 4: 'MAP_OUT'}
GEO = dict(p=(420, 324), r=100.0, flip=3.0, phase=0.0)
LAY = dict(ship=(110, 324), v0=(210, 0), fuel=1.0, G=(513, 480), planets=[], geo=[GEO])
# (이름, 배치, L, run 인자)
CASES = [
    ('geo_green_cw', LAY, 0, {}),
    ('geo_purple_ccw', LAY, 180, {}),
    ('geo_one_period_later', LAY, 360, {}),
    ('geo_flip_inside', LAY, 100, {}),
    ('geo_item_ability_off', dict(LAY, geo=[dict(GEO, item='ability_off')]), 0, {}),
]


def engine_frames(code, fr):
    if code == 0: return 7200
    return fr if code == 1 else (fr - 1 if code in (4, 8, 10) else fr + 1)


if __name__ == '__main__':
    for name, lay, L, kw in CASES:
        o = run(lay, [0], [0], L=L, maxf=7300, **kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(name, CODE[c], 'sim_fr', f, 'engine', engine_frames(c, f), 'geo_f', int(o['geo_f'][0]))
