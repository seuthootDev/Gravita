# T76a 테스트 씬(scenes/tests/objects/T76a_Frb.tscn)의 시뮬 결과(sim18). 엔진 ReplayRunner OBJ 줄과 결과·프레임·민 횟수가 같아야 한다.
# 프레임 비교: Goal WIN = 시뮬 fr, 몸 충돌 = fr + 1, MAP_OUT = fr − 1.
# Medium 전파 돌풍 행성 (576,324) 위상 0(프레임 0·180·360…에 터짐). 우주선 (110,100)·(200,0)이 행성 위를 지난다.
#   출발 60 = 파면이 행성 오른쪽 위(646,136)에서 우주선을 잡아 밖(위)으로 밀어 오른쪽 Goal (1005,197) /
#   출발 120 = 파면이 비켜 가(n 0) 중력에 휘어 아래 맵 밖 / 능력 무효 = 같은 아래 맵 밖 / 중력 제거(출발 90) = 중력 없이 직진하다 파면에 밀려 위로 맵 밖(돌풍은 중력 아이템 밖) /
#   상한 210 = 밀린 속도가 깎여 다른 결과 /
#   한 번만: 우주선 (646,324)·(300,0) 출발 4 = 몸체 바로 밖에서 바깥으로 파면보다 빨리 달리다 중력에 느려져 파면에 밀리고
#   (밀린 뒤 다시 파면보다 빨라짐) 또 따라잡힌다 → 같은 파면이라 안 밂 → 되돌아와 행성 충돌(frb_once=False면 두 번 밀려 맵 밖).
import numpy as np
from sim18 import run
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT'}
FRB = dict(p=(576, 324), cls=1, ab='frb', phase=0.0)
LF = dict(ship=(110, 100), v0=(200, 0), fuel=1.0, G=(1005, 197), planets=[FRB])
ONCE = dict(LF, ship=(646, 324), v0=(300, 0))
CASES = [
    ('frb_push', LF, dict(L=60)),
    ('frb_miss', LF, dict(L=120)),
    ('frb_ability_off', dict(LF, planets=[dict(FRB, item='ability_off')]), dict(L=60)),
    ('frb_gravity_off', dict(LF, planets=[dict(FRB, item='gravity_off')]), dict(L=90)),
    ('frb_cap', dict(LF, vmax=210.0), dict(L=60)),
    ('frb_once', ONCE, dict(L=4)),
    ('frb_once_off(대조, 엔진 없음)', ONCE, dict(L=4, frb_once=False)),
]


def engine_frames(code, fr):
    if code == 0: return 7200
    return fr if code == 1 else (fr - 1 if code in (4, 8, 10) else fr + 1)


if __name__ == '__main__':
    for name, lay, kw in CASES:
        o = run(lay, [0], [0], maxf=7300, **kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(name, CODE[c], 'sim_fr', f, 'engine', engine_frames(c, f), 'frb_n', int(o['frb_n'][0]), 'frb_f', int(o['frb_f'][0]),
              'peak', round(float(o['peak'][0])))
