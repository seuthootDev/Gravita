# T91 테스트 씬(scenes/tests/objects/T91_Magnetar/Ring/FinaleMag.tscn)의 시뮬 결과(sim20). 엔진 ReplayRunner OBJ 줄과 결과·프레임·mgrf가 같아야 한다.
# 프레임 비교: Goal WIN = 시뮬 fr, 몸 충돌 = fr + 1, MAP_OUT·SGR = fr − 1, 피날레 = 진입 프레임(fin_f).
# 꺾임: Small 마그네타 (576,324) 반시계(spin −1), 위상 0(링 프레임 0~31·300~331). 우주선 (176,276)·(300,0), 출발 60 → 행성 위를 지나며
#   위로 꺾여 Goal (705,125) / 시계 = 행성 쪽으로 꺾여 충돌 / 능력 무효 = 중력만이라 충돌 / 중력 강화 = 그래도 꺾여 WIN / 제거 = 맵 밖.
# 링: 같은 마그네타, 우주선 (176,194)·(300,0)이 영역 밖(중심 거리 ≥ 130)으로 영향권을 지남. 출발 120 = 링 사이 WIN (960,347) /
#   출발 240 = 링에 닿아 SGR / 보호막·능력 무효 = WIN.
# 피날레: FinaleZone (400,470) r60 ride, 피날레 길(T96c 전 부스터) = Small 마그네타 (640,422) spin 1(T96c부터 처음부터 켜짐, 퍼즐 길엔 안 닿음). 우주선 (160,470)·(260,0), 출발 30.
#   진입 72 → 마그네타 영역에서 아래로 꺾여 Goal (737,598) 도착 / spin −1 = 위로 꺾여 못 닿음(맵 밖 끝, 결과는 둘 다 WIN 72).
# 꺾임 각 표(진입 위치 ±20px → 차이): python t91bend.py <MGR_MARGIN> <MGR_TURN>.
from sim22 import run  # T96c: sim20과 같은 결과(피날레 기믹이 퍼즐 길에 안 닿음)
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 12: 'LOST', 13: 'FTIME', 14: 'SGR'}
MP = dict(p=(576, 324), cls=0, ab='magnetar', spin=-1, phase=0.0)
BEND = dict(ship=(176, 276), v0=(300, 0), fuel=1.0, G=(705, 125), planets=[MP])
RING = dict(ship=(176, 194), v0=(300, 0), fuel=1.0, G=(960, 347), planets=[MP])
FB = dict(p=(640, 422), cls=0, ab='magnetar', spin=1)
FIN = dict(ship=(160, 470), v0=(260, 0), fuel=1.0, fin=dict(p=(400, 470), r=60.0, G=(737, 598), vmax=900.0, maxf=600, boosters=[FB]))
CASES = [  # 이름, 배치, L, 그 밖
    ('mgr_ccw_bend', BEND, 60, {}),
    ('mgr_cw_crash', dict(BEND, planets=[dict(MP, spin=1)]), 60, {}),
    ('mgr_ability_off', dict(BEND, planets=[dict(MP, item='ability_off')]), 60, {}),
    ('mgr_gravity_up', dict(BEND, planets=[dict(MP, item='gravity_up')]), 60, {}),
    ('mgr_gravity_off', dict(BEND, planets=[dict(MP, item='gravity_off')]), 60, {}),
    ('sgr_between', RING, 120, {}),
    ('sgr_hit', RING, 240, {}),
    ('sgr_shield', RING, 240, dict(ship_items=('shield',))),
    ('sgr_ability_off', dict(RING, planets=[dict(MP, item='ability_off')]), 240, {}),
    ('fin_mag_arrive', FIN, 30, {}),
    ('fin_mag_flip', dict(FIN, fin=dict(FIN['fin'], boosters=[dict(FB, spin=-1)])), 30, {}),
]


def engine_frames(code, fr):
    if code == 0: return 7200
    return fr if code in (1, 12, 13) else (fr - 1 if code in (4, 8, 10, 11, 14) else fr + 1)


if __name__ == '__main__':
    for name, lay, L, kw in CASES:
        o = run(lay, [0], [0], L=L, maxf=7300, **kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        extra = ' arrived %s age %d' % (c == 1, int(o['fin_age'][0])) if 'fin' in lay else ''
        print(name, CODE[c], 'sim_fr', f, 'engine', engine_frames(c, f), 'mgrf', int(o['mgr_f'][0]), 'shield_f', int(o['shield_f'][0]) if 'shield_f' in o else -1, extra)
