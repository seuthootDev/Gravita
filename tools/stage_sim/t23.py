# T23 테스트 씬 3개(scenes/tests/objects/T23_*.tscn)의 시뮬 결과. 엔진 ReplayRunner OBJ 줄과 결과·프레임이 같아야 한다.
# 프레임 비교: Area 결과(WIN·충돌)는 엔진 frame = 시뮬 fr, MAP_OUT은 엔진이 frame++ 전에 판정하므로 엔진 = 시뮬 fr − 1.
import numpy as np
from sim11 import run
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 6: 'HAZARD', 7: 'PULSAR'}
LAY = {
    'pulsar': dict(ship=(120, 190), v0=(160, 0), fuel=1.0, G=(1030, 190),
                   pulsar=[dict(p=(576, 330), on=2.0, off=5.0, phase=0.0)]),
    'reflector': dict(ship=(140, 120), v0=(150, 110), fuel=1.0, G=(702, 140),
                      refl=[dict(p=(560, 450), ang=-0.25, len=200)]),
    'charger': dict(ship=(110, 420), v0=(50, 0), fuel=2.0, G=(1040, 420),
                    planets=[dict(p=(640, 600), cls=0)], charger=[(330, 420)]),
}
# (이름, 배치, 추진 [A,B], 출발 L, 끄기 인자)
CASES = [
    ('pulsar', 'pulsar', [], 120, {}),
    ('pulsar', 'pulsar', [], 0, {}),
    ('pulsar', 'pulsar', [], 0, dict(pulsar_on_flag=False)),
    ('reflector', 'reflector', [], 0, {}),
    ('reflector', 'reflector', [], 0, dict(refl_on=False)),
    ('charger', 'charger', [0, 600], 0, {}),
    ('charger', 'charger', [0, 600], 0, dict(charger_on=False)),
]


def one(name, AB, L, kw, lay=None):
    lay = lay or LAY[name]
    A, B = (AB if AB else [0, 0])
    o = run(lay, [A], [B], L=L, maxf=2400, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), float(1 - o['used'][0]), int(o['bounces'][0]), int(o['charge_f'][0])


if __name__ == '__main__':
    for name, key, AB, L, kw in CASES:
        print(name, AB, L, kw, one(key, AB, L, kw))
