# T74 테스트 씬(scenes/tests/objects/T74_Belt.tscn·T74_Venus.tscn)의 시뮬 결과(sim17). 엔진 ReplayRunner OBJ 줄과 결과·프레임이 같아야 한다.
# 프레임 비교: Goal WIN = 시뮬 fr, 몸 충돌 = fr + 1, MAP_OUT = fr − 1.
# 띠: 중력 없음. 우주선 (111,324)·(150,0) 직진(경계 동률을 피해 111) → 바람 띠 (420,324) 300×120 오른쪽 120 → Goal (821,331).
#   순풍 = 빨라져 일찍 WIN / 맞바람(띠 180°) = 멈췄다 밀려 왼쪽 맵 밖 / 상한 200 = 늦게 WIN / 옆바람(띠 60° = 오른쪽 아래로) = 아래로 꺾여 맵 밖 /
#   능력 무효 = 150 그대로 늦게 WIN.
# 금성: Medium 바람 행성 (576,324), 고리 80~168. 우주선 (110,210)·(180,0) 행성 위를 지남.
#   시계(순풍) = 바람이 행성 둘레를 한 바퀴 실어 돌린 뒤 오른쪽 Goal (932,187) / 반시계(맞바람) = 행성 충돌 /
#   능력 무효 = 행성 충돌 / 중력 제거 = 바람만 받아 고리 위쪽을 곧게 지나 빨라져 같은 Goal에 먼저.
import numpy as np
from sim17 import run
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT'}
BELT = dict(p=(420, 324), size=(300, 120), ang=0.0)
LB = dict(ship=(111, 324), v0=(150, 0), fuel=1.0, G=(821, 331), planets=[], wind=[BELT])
VEN = dict(p=(576, 324), cls=1, ab='wind', spin=1)
LV = dict(ship=(110, 210), v0=(180, 0), fuel=1.0, G=(932, 187), planets=[VEN])
CASES = [
    ('wind_belt_tail', LB, {}),
    ('wind_belt_head', dict(LB, wind=[dict(BELT, ang=180.0)]), {}),
    ('wind_belt_cap', dict(LB, vmax=200.0), {}),
    ('wind_belt_cross', dict(LB, wind=[dict(BELT, ang=60.0)]), {}),
    ('wind_belt_ability_off', dict(LB, wind=[dict(BELT, item='ability_off')]), {}),
    ('venus_cw', LV, {}),
    ('venus_ccw', dict(LV, planets=[dict(VEN, spin=-1)]), {}),
    ('venus_ability_off', dict(LV, planets=[dict(VEN, item='ability_off')]), {}),
    ('venus_gravity_off', dict(LV, planets=[dict(VEN, item='gravity_off')]), {}),
]


def engine_frames(code, fr):
    if code == 0: return 7200
    return fr if code == 1 else (fr - 1 if code in (4, 8, 10) else fr + 1)


if __name__ == '__main__':
    for name, lay, kw in CASES:
        o = run(lay, [0], [0], maxf=7300, **kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(name, CODE[c], 'sim_fr', f, 'engine', engine_frames(c, f), 'wind_f', int(o['wind_f'][0]), 'peak', round(float(o['peak'][0])))
