# T42 테스트 씬 2개(scenes/tests/objects/T42_*.tscn)의 시뮬 결과. 엔진 ReplayRunner OBJ 줄과 결과·프레임이 같아야 한다.
# 프레임 비교는 t30.py와 같다: Goal WIN = 시뮬 fr, 몸 충돌 = fr + 1, MAP_OUT·HEAT = fr − 1. 구름 숨김 = cloud_f(엔진 cloud_frames).
# 자기장: Small 자기장 행성 (576,380), 출발 (110,250)·(210,0). 시계(spin 1) = 행성 아래로 U턴해 왼쪽 Goal (296,386),
#   반시계 = 위로 휘어 오른쪽 맵 밖, 능력 끔 = 중력만 받아 아래로 맵 밖.
# 구름: 중력 없음, 출발 (110,324)·(210,0) 직진, 구름 (576,324) r 100을 지나 Goal (1000,324). 구름 안에서 추진 [120,150].
from sim12 import run
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
MAG = lambda spin: dict(ship=(110, 250), v0=(210, 0), fuel=2.0, G=(296, 386), planets=[dict(p=(576, 380), cls=0, ab='mag', spin=spin)])
LAY = {
    'mag_cw': MAG(1), 'mag_ccw': MAG(-1),
    'cloud': dict(ship=(110, 324), v0=(210, 0), fuel=2.0, G=(1000, 324), planets=[], clouds=[dict(p=(576, 324), r=100.0)]),
}
# (이름, 배치, 추진 [A,B], 끄기 인자)
CASES = [
    ('mag_cw_uturn', 'mag_cw', [0, 0], {}),
    ('mag_ccw_out', 'mag_ccw', [0, 0], {}),
    ('mag_ability_off', 'mag_cw', [0, 0], dict(ability_on=False)),
    ('cloud_hides', 'cloud', [120, 150], {}),
    ('cloud_ability_off', 'cloud', [120, 150], dict(ability_on=False)),
]


def one(key, AB, kw):
    o = run(LAY[key], [AB[0]], [AB[1]], maxf=7300, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), int(o['mag_f'][0]), int(o['cloud_f'][0])


if __name__ == '__main__':
    for name, key, AB, kw in CASES:
        print(name, AB, kw, one(key, AB, kw))
