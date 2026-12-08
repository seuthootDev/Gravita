# T56 테스트 씬 3개(scenes/tests/objects/T56_*.tscn)의 시뮬 결과(sim13). 엔진 ReplayRunner OBJ 줄과 결과·프레임이 같아야 한다.
# 프레임 비교(t30.py와 같음): Goal WIN = 시뮬 fr, 몸 충돌(행성·블랙홀) = fr + 1, MAP_OUT·HEAT = fr − 1.
# 연료: Medium 행성 (300,324), 출발 (470,324)·(80,0), 연료 1.4초 끝까지 꾹 → 기본은 다시 끌려와 충돌, 1.5배면 탈출해 Goal (1000,324).
# 보호막: Small 행성 (576,324), 출발 (110,274)·(300,0) 무추진 → 가장자리를 스쳐 충돌, 보호막이면 통과해 Goal (902,542).
#   정면: 같은 씬에서 출발 (726,324)·(−20,0) → 행성을 뚫고 지나 다시 끌려와 충돌(보호막은 첫 충돌에서 깨짐).
# 블랙홀: 출발 (110,324)·(200,0) → 블랙홀 (576,324). 보호막이 있어도 BLACK_HOLE.
from sim13 import run
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 8: 'HEAT'}
FUEL = dict(ship=(470, 324), v0=(80, 0), fuel=1.4, G=(1000, 324), planets=[dict(p=(300, 324), cls=1)])
SHIELD = dict(ship=(110, 274), v0=(300, 0), fuel=1.0, G=(902, 542), planets=[dict(p=(576, 324), cls=0)])
HEAD = dict(SHIELD, ship=(726, 324), v0=(-20, 0))
BH = dict(ship=(110, 324), v0=(200, 0), fuel=1.0, G=(1000, 324), planets=[], bh=[(576, 324)])
# 천체 아이템 배율(planets 항목 'item'): 연료 씬 행성 약화 = 기본 1.4초로 탈출 / 보호막 씬 행성 제거·역중력 = 안 휘고 맵 밖.
def _item(lay, it):
    return dict(lay, planets=[dict(lay['planets'][0], item=it)])
# (이름, 배치, 추진 [A,B], 우주선 아이템)
CASES = [
    ('fuel_base_falls_back', FUEL, [0, 9999], ()),
    ('fuel_boost_escapes', FUEL, [0, 9999], ('fuel_boost',)),
    ('shield_none_graze_crash', SHIELD, [0, 0], ()),
    ('shield_graze_pass', SHIELD, [0, 0], ('shield',)),
    ('shield_head_on_recrash', HEAD, [0, 0], ('shield',)),
    ('shield_black_hole', BH, [0, 0], ('shield',)),
    ('fuel_planet_gravity_down', _item(FUEL, 'gravity_down'), [0, 9999], ()),
    ('graze_planet_gravity_off', _item(SHIELD, 'gravity_off'), [0, 0], ()),
    ('graze_planet_invert', _item(SHIELD, 'gravity_invert'), [0, 0], ()),
]


def engine_frames(code, fr):
    return fr if code == 1 else (fr - 1 if code in (4, 8) else fr + 1)


if __name__ == '__main__':
    for name, lay, AB, items in CASES:
        o = run(lay, [AB[0]], [AB[1]], maxf=7300, ship_items=items)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(name, items, CODE[c], 'sim_fr', f, 'engine', engine_frames(c, f), 'shield_f', int(o['shield_f'][0]))
