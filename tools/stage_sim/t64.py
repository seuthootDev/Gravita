# T64 테스트 씬(scenes/tests/objects/T64_Rail.tscn)의 시뮬 결과(sim15). 엔진 ReplayRunner OBJ 줄과 결과·프레임이 같아야 한다.
# 프레임 비교: Goal WIN = 시뮬 fr, Area 충돌(소행성·행성) = fr + 1, MAP_OUT = fr − 1, TIMEOUT = 7200.
# 배치: 우주선 (100,560)·(200,0) → 입구 (260,560) → 길이 약 1226 띠가 오른쪽으로 돌아 위로 → 출구 (520,150)에서 왼쪽으로 내림 → Goal (250,150).
#   길 안쪽 Medium 행성 (690,340): 길 위에서는 중력 없음(그대로 돎), 레일·소행성을 없애면 행성에 휘어 위로 맵 밖.
#   소행성 (1230,350)·(−80,0): 그대로 타면(속력 200) 길 오른쪽(약 892,350)에서 만남 = HAZARD /
#   길 위에서 끝까지 밀면(속력 → 상한 397) 먼저 지나 WIN / 2초 늦게 출발하면 소행성이 이미 지나 WIN / 보호막이면 통과 WIN.
import numpy as np
from sim15 import run
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 6: 'HAZARD'}
RAIL = dict(pts=[(260, 560), (600, 560), (860, 440), (880, 250), (720, 150), (520, 150)])
LAY = dict(ship=(100, 560), v0=(200, 0), fuel=1.5, G=(250, 150), planets=[dict(p=(690, 340), cls=1)], rail=[RAIL],
           ast=[dict(p=(1230, 350), v=(-80, 0))])
# (이름, 배치, L, 추진 [A,B], run 인자)
CASES = [
    ('rail_coast_asteroid', LAY, 0, [0, 0], {}),
    ('rail_thrust_ahead', LAY, 0, [40, 9999], {}),
    ('rail_late_launch', LAY, 120, [0, 0], {}),
    ('rail_shield_pass', LAY, 0, [0, 0], dict(ship_items=('shield',))),
    ('rail_removed', dict(LAY, ast=[]), 0, [0, 0], dict(rail_on=False)),
    ('rail_no_asteroid', dict(LAY, ast=[]), 0, [0, 0], {}),
]


def engine_frames(code, fr):
    if code == 0: return 7200
    return fr if code == 1 else (fr - 1 if code in (4, 8, 10) else fr + 1)


if __name__ == '__main__':
    for name, lay, L, T, kw in CASES:
        o = run(lay, [max(T[0], L)], [max(T[1], L)], L=L, maxf=7300, **kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(name, CODE[c], 'sim_fr', f, 'engine', engine_frames(c, f), 'board_f', int(o['board_f'][0]),
              'exit_f', int(o['exit_f'][0]), 'used', round(float(o['used'][0]), 3), 'shield_f', int(o['shield_f'][0]))
