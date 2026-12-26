# T161a 붕괴 블랙홀(sim44).  사용: python t161a.py eq [seed 수] | obj
#  eq:  붕괴 블랙홀 없는 배치(t151b eq와 같은 표)에서 sim44 == sim42(비트까지, sw_f 칸은 sim44만).
#  obj: 테스트 씬 T161a_Collapse 기대값(= ReplayRunner OBJ 줄). 행성 M이 길 위에 있고 그 아래 붕괴 블랙홀(제한 10초).
#  프레임 규약(t58): 엔진 frames = Goal WIN fr · MAP_OUT·지평선 BLACK_HOLE·COLLAPSE fr − 1(_apply_hazards, DISK와 같음) · 몸 충돌 fr + 1.
#  swf = 첫 삼킴 frame(엔진 collapse_swallow_frame) — 출발 전에 삼키면 엔진은 그 frame, 시뮬은 출발 frame이라 출발 뒤 삼킴 줄만 잰다.
import sys, numpy as np
import sim42, sim44
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 21: 'COLLAPSE'}
COL = dict(ship=(100, 470), v0=(260, 0), fuel=1.0, G=(1050, 560), vmax=600.0, wb=(0, 0, 1152, 648),
           planets=[dict(cls=1, p=(576, 470))],
           collapse=dict(p=(576, 620), r0=200.0, r1=520.0, s0=1e6, s1=3e6, limit=10.0))
NOP = dict(COL, planets=[])
# (이름, 배치, L) — 추진 없음. 엔진 OBJ 줄 이름과 같다
OBJ = [('collapse_planet', COL, 0), ('collapse_swallowed', COL, 280), ('collapse_timeout', COL, 340),
       ('collapse_horizon', COL, 400), ('collapse_no_planet', NOP, 0)]


def eng(c, f):
    return 7200 if c == 0 else (f if c == 1 else (f - 1 if c in (4, 5, 8, 10, 18, 19, 21) else f + 1))


def show():
    for nm, lay, L in OBJ:
        o = sim44.run(lay, [L], [L], L=L, maxf=7300)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(nm, CODE.get(c, c), 'engine', eng(c, f), 'swf', int(o['sw_f'][0]))


def eq(seed=0, cnt=20):
    import t106, t151b
    t151b.sim41, t151b.sim42 = sim42, sim44  # t151b.eq 표를 그대로: 옛 = sim42, 새 = sim44
    same0 = t106.same
    t106.same = lambda o1, o2: same0(o1, {k: v for k, v in o2.items() if k != 'sw_f'})
    t151b.eq(seed, cnt)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    else: show()
