# T80 테스트 씬(scenes/tests/objects/T80_Blue/Giant/Tgf.tscn)의 시뮬 결과(sim19). 엔진 ReplayRunner OBJ 줄과 결과·프레임·jetf·locked가 같아야 한다.
# 프레임 비교: Goal WIN = 시뮬 fr, 몸 충돌 = fr + 1, MAP_OUT·JET = fr − 1.
# 블루: Medium (400,324) 빔 오른쪽. 우주선 (460,324)이 빔을 따라 380으로 바깥으로 → 빔이 밀어 영향권을 벗어나 Goal (1000,324) /
#   능력 무효 = 되떨어져 행성 충돌 / 빔 왼쪽(180°) = 빔 밖이라 같은 충돌 / 중력 강화 = 빔을 받아도 못 벗어남.
# 자이언트: Medium (576,470) 빔 위로(꼭대기 y 230), 위상 0(프레임 0~89 켜짐, 240 주기). 우주선 (110,250)·(200,0)이 빔을 가로질러
#   행성 오른쪽으로 떨어져 Goal (792,600). 출발 60 = 꺼진 빔 통과 WIN / 출발 120 = 켜진 빔 JET / 보호막·능력 무효 = 통과 WIN.
# TGF: Medium (400,324), 우주선 (480,324)·(300,0) 꾹(연료 1.5초). 출발 60 = 섬광 전에 영역을 빠져나가 Goal (1000,324) /
#   출발 0 = 섬광(프레임 0~11)에 영역 안 → 71프레임 잠김 → 되떨어져 충돌 / 능력 무효 = WIN.
#   (보호막 + 출발 0은 잠김 71 그대로, 충돌을 통과한 뒤 행성 속을 오가며 TIMEOUT — 7200프레임이라 테스트에서 뺌)
from sim19 import run
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 11: 'JET'}
BP = dict(p=(400, 324), cls=1, ab='blue', dir=0.0)
BLUE = dict(ship=(460, 324), v0=(380, 0), fuel=1.0, G=(1000, 324), planets=[BP])
GP = dict(p=(576, 470), cls=1, ab='giant', dir=-90.0, phase=0.0)
GIANT = dict(ship=(110, 250), v0=(200, 0), fuel=1.0, G=(792, 600), planets=[GP])
TP = dict(p=(400, 324), cls=1, ab='tgf', phase=0.0)
TGF = dict(ship=(480, 324), v0=(300, 0), fuel=1.5, G=(1000, 324), planets=[TP])
HOLD = 400
CASES = [  # 이름, 배치, L, 추진(A,B는 L 기준), 그 밖
    ('blue_push', BLUE, 60, None, {}),
    ('blue_ability_off', dict(BLUE, planets=[dict(BP, item='ability_off')]), 60, None, {}),
    ('blue_dir_back', dict(BLUE, planets=[dict(BP, dir=180.0)]), 60, None, {}),
    ('blue_gravity_up', dict(BLUE, planets=[dict(BP, item='gravity_up')]), 60, None, {}),
    ('giant_off_pass', GIANT, 60, None, {}),
    ('giant_on_fail', GIANT, 120, None, {}),
    ('giant_shield', GIANT, 120, None, dict(ship_items=('shield',))),
    ('giant_ability_off', dict(GIANT, planets=[dict(GP, item='ability_off')]), 120, None, {}),
    ('tgf_clear', TGF, 60, HOLD, {}),
    ('tgf_lock', TGF, 0, HOLD, {}),
    ('tgf_ability_off', dict(TGF, planets=[dict(TP, item='ability_off')]), 0, HOLD, {}),
]


def engine_frames(code, fr):
    if code == 0: return 7200
    return fr if code == 1 else (fr - 1 if code in (4, 8, 10, 11) else fr + 1)


if __name__ == '__main__':
    for name, lay, L, hold, kw in CASES:
        A, B = (L, L + hold) if hold else (0, 0)
        o = run(lay, [A], [B], L=L, maxf=7300, **kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(name, CODE[c], 'sim_fr', f, 'engine', engine_frames(c, f), 'jetf', int(o['jet_f'][0]), 'locked', int(o['lock_f'][0]),
              'fuel', round(float(o['fuel'][0]), 3), 'shield_f', int(o['shield_f'][0]))
