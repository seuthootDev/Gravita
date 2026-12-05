# T30 테스트 씬 2개(scenes/tests/objects/T30_*.tscn)의 시뮬 결과. 엔진 ReplayRunner OBJ 줄과 결과·프레임이 같아야 한다.
# 프레임 비교: Goal WIN(area_entered)은 엔진 = 시뮬 fr, 몸 충돌(body_entered, PLANET 등)은 엔진 = fr + 1(T24 펄서와 같음),
# MAP_OUT·HEAT는 엔진이 frame++ 전에 판정하므로 엔진 = 시뮬 fr − 1. 엔진 궤적은 시뮬과 소수 4자리까지 같다(T30 확인).
from sim12 import run
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
P = (576, 380)
LAY = {
    'ice': dict(ship=(110, 270), v0=(210, 0), fuel=2.0, G=(782, 590), planets=[dict(p=P, cls=0, ab='ice')]),
    'fire': dict(ship=(110, 270), v0=(250, 0), fuel=2.0, G=(682, 527), planets=[dict(p=P, cls=1, ab='fire')]),
}
# (이름, 배치, 추진 [A,B], 끄기 인자)
CASES = [
    ('ice_drag_captures', 'ice', [0, 0], {}),
    ('ice_ability_off', 'ice', [0, 0], dict(ability_on=False)),
    ('fire_orbit_heat', 'fire', [0, 0], {}),
    ('fire_ability_off', 'fire', [0, 0], dict(ability_on=False)),
    ('fire_fast_pass', 'fire', [0, 90], {}),
]


def one(key, AB, kw):
    o = run(LAY[key], [AB[0]], [AB[1]], maxf=7300, **kw)
    return CODE[int(o['res'][0])], int(o['fr'][0]), round(float(o['peak_heat'][0]), 3), int(o['frost_f'][0])


if __name__ == '__main__':
    for name, key, AB, kw in CASES:
        print(name, AB, kw, one(key, AB, kw))
