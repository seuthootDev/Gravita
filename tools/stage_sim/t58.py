# T58 테스트 씬(scenes/tests/objects/T58_*.tscn)의 시뮬 결과(sim14). 엔진 ReplayRunner OBJ 줄과 결과·프레임이 같아야 한다.
# 프레임 비교: Goal WIN = 시뮬 fr, Area 충돌(행성·폭풍) = fr + 1, MAP_OUT·HEAT·CORONA(frame++ 전 판정) = fr − 1, TIMEOUT = 7200.
# 태양: 태양 (576,324) 플레어 주기 4초·켜짐 1.2초. 출발 (110,100)·(300,0) 무추진 → 근점 136.5(프레임 113)에서 휘어 Goal (527,571).
#   L 0 = 잔잔할 때 지나 WIN / L 160 = 근점이 플레어 = CORONA / 보호막이면 통과 / 플레어 끔(period 0)이면 WIN / 중력 약화면 덜 휘어 맵 밖.
# 요정: Medium 요정 행성 (576,220) 부채꼴 아래. 출발 (110,400)·(100,0), 연료 0.4. 추진 [0,24](다 씀) → 부채꼴 지나며 급유 →
#   [194,∞) 다시 밀어 Goal (324,78). 능력 무효면 급유 없음 → 맵 밖. 머묾: 출발 (576,420)·(135,0) 무추진 = 원점이 부채꼴 안인 궤도 → HEAT,
#   능력 끔이면 궤도에 머묾(TIMEOUT).
# 폭풍 공전: Small 행성 (576,324) + 폭풍 r 36이 반경 142·0.6 rad/s(위상 −2.51)로 돈다. 출발 (110,170)·(250,0) 무추진,
#   L 0 = 근점에서 폭풍과 만남 STORM / L 180 = 지난 뒤 WIN (959,337). 폭풍 고정: (576,324) r 40, 출발 (110,324)·(250,0) 직진.
import numpy as np
from sim14 import run
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 8: 'HEAT', 9: 'STORM', 10: 'CORONA'}
SUN = dict(p=(576, 324), period=4.0, on=1.2, phase=0.0)
SUNL = dict(ship=(110, 100), v0=(300, 0), fuel=1.0, G=(527, 571), sun=[SUN])
SPR = dict(p=(576, 220), cls=1, ab='sprite', fan=90)
SPRL = dict(ship=(110, 400), v0=(100, 0), fuel=0.4, G=(324, 78), planets=[SPR])
LING = dict(SPRL, ship=(576, 420), v0=(135, 0))
ORB = dict(ship=(110, 170), v0=(250, 0), fuel=1.0, G=(959, 337), planets=[dict(p=(576, 324), cls=0)],
           storm=[dict(orbit=(576, 324, 142, 0.6, -2.51), r=36)])
FIX = dict(ship=(110, 324), v0=(250, 0), fuel=1.0, G=(1000, 324), planets=[], storm=[dict(p=(576, 324), r=40)])
# (이름, 배치, L, 추진 [A,B,A2,B2], run 인자)
CASES = [
    ('sun_calm_pass', SUNL, 0, [0, 0, 0, 0], {}),
    ('sun_flare_corona', SUNL, 160, [0, 0, 0, 0], {}),
    ('sun_flare_shield', SUNL, 160, [0, 0, 0, 0], dict(ship_items=('shield',))),
    ('sun_no_flare', dict(SUNL, sun=[dict(SUN, period=0)]), 160, [0, 0, 0, 0], {}),
    ('sun_gravity_down', dict(SUNL, sun=[dict(SUN, item='gravity_down')]), 0, [0, 0, 0, 0], {}),
    ('sprite_refuel', SPRL, 0, [0, 24, 194, 9999], {}),
    ('sprite_item_ability_off', dict(SPRL, planets=[dict(SPR, item='ability_off')]), 0, [0, 24, 194, 9999], {}),
    ('sprite_linger_heat', LING, 0, [0, 0, 0, 0], {}),
    ('sprite_linger_ability_off', LING, 0, [0, 0, 0, 0], dict(ability_on=False)),
    ('storm_orbit_hit', ORB, 0, [0, 0, 0, 0], {}),
    ('storm_orbit_gap', ORB, 180, [0, 0, 0, 0], {}),
    ('storm_fixed_hit', FIX, 0, [0, 0, 0, 0], {}),
    ('storm_fixed_shield', FIX, 0, [0, 0, 0, 0], dict(ship_items=('shield',))),
    ('storm_fixed_removed', dict(FIX, storm=[]), 0, [0, 0, 0, 0], {}),
]


def engine_frames(code, fr):
    if code == 0: return 7200
    return fr if code == 1 else (fr - 1 if code in (4, 8, 10) else fr + 1)


if __name__ == '__main__':
    for name, lay, L, T, kw in CASES:
        o = run(lay, [max(T[0], L)], [max(T[1], L)], L=L, A2=np.array([T[2]]), B2=np.array([T[3]]), maxf=7300, **kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(name, CODE[c], 'sim_fr', f, 'engine', engine_frames(c, f), 'sprite_f', int(o['sprite_f'][0]),
              'peak_heat', round(float(o['peak_heat'][0]), 2), 'shield_f', int(o['shield_f'][0]))
