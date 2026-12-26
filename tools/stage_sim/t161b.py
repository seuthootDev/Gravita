# T161b 초가속 반사판 + 붕괴 마그네타(sim44).  사용: python t161b.py obj | scan
#  obj: 테스트 씬 기대값(= ReplayRunner OBJ 줄). T161b_Reflector(초가속 반사판 하나) · T145b_Flare + props hyper(붕괴 마그네타) ·
#       T161b_Swallow(붕괴 블랙홀이 붕괴 마그네타·초가속 반사판을 삼킴). eq는 t161a.py eq(붕괴·초강화 없는 배치 sim44 == sim42).
#  프레임 규약(t58): 엔진 frames = Goal WIN fr · MAP_OUT·SGR·FLARE·BLACK_HOLE·COLLAPSE fr − 1 · 몸 충돌 fr + 1.
#  swf: 출발 전에 삼키면 엔진은 그 frame, 시뮬은 출발 frame(T161a 한계 ③) — 출발 뒤 삼킴만 같다.
import sys, math
import sim44
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 14: 'SGR', 20: 'FLARE', 21: 'COLLAPSE'}
HR = dict(p=(600, 400), ang=math.pi/2, len=120.0, hyper=True)
REF = dict(ship=(100, 150), v0=(240, 120), fuel=1.0, G=(331, 534), vmax=600.0, wb=(0, 0, 1152, 648), refl=[HR])
REFE = dict(REF, refl=[dict(HR, p=(600, 328))])  # 판 끝: 초가속(반길이 75)만 닿음
BOOST = dict(REF, refl=[dict(HR, hyper=False, boost=True)])
MP = dict(p=(576, 324), cls=0, ab='magnetar', spin=-1, phase=10.0, strong=True)  # T145b_Flare 배치
RING = dict(ship=(176, 194), v0=(300, 0), fuel=1.0, G=(960, 347), planets=[dict(MP, hyper=True)])
RING0 = dict(RING, planets=[MP])
SW = dict(ship=(100, 300), v0=(260, 0), fuel=1.0, G=(1050, 300), vmax=600.0, wb=(0, 0, 1152, 648),
          planets=[dict(p=(560, 560), cls=0, ab='magnetar', spin=-1, phase=0.0, strong=True, hyper=True)],
          refl=[dict(p=(700, 300), ang=math.pi/2, len=120.0, hyper=True)],
          collapse=dict(p=(700, 560), body0=24.0, body1=300.0, r0=200.0, r1=520.0, s0=1e6, s1=3e6, limit=20.0))
SWN = {k: v for k, v in SW.items() if k != 'collapse'}


def off(lay, key):
    return dict(lay, **{key: [dict(o, item='ability_off') for o in lay[key]]})


# (이름, 배치, L, ship_items) — 엔진 OBJ 줄 이름과 같다. swallow_* = T161b_Swallow(G 1050,360)
SWG = dict(SW, G=(1050, 360)); SWNG = dict(SWN, G=(1050, 360)); SWR = dict(SWG, refl=[])
OBJ = [('hyper_bounce', REF, 0, ()), ('hyper_boost_compare', BOOST, 0, ()), ('hyper_ability_off', off(REF, 'refl'), 0, ()),
       ('hyper_edge', REFE, 0, ()), ('hyper_edge_off', off(dict(REFE, ship=(103, 150)), 'refl'), 0, ()),  # 출발 x 103: 100이면 맵 밖이 303.0f 딱 맞아 float 동점
       ('cmag_l0', RING, 0, ()), ('cmag_flare', RING, 200, ()), ('cmag_shield', RING, 200, ('shield',)),
       ('cmag_ability_off', off(RING, 'planets'), 200, ()),
       ('swallow_flare', SWG, 200, ()), ('swallow_bounce', SWG, 300, ()), ('swallow_pass', SWG, 600, ()),
       ('swallow_no_hole', SWNG, 600, ()), ('swallow_no_refl', SWR, 300, ())]


def eng(c, f):
    return 7200 if c == 0 else (f if c == 1 else (f - 1 if c in (4, 5, 8, 10, 14, 18, 19, 20, 21) else f + 1))


def one(lay, L, items=()):
    o = sim44.run(lay, [L], [L], L=L, maxf=7300, ship_items=items)
    c = int(o['res'][0]); f = int(o['fr'][0])
    return CODE.get(c, c), eng(c, f), int(o['sw_f'][0]), int(o['bounces'][0]) if 'bounces' in o else -1


def show(rows=OBJ):
    for nm, lay, L, items in rows:
        print(nm, *one(lay, L, items))


def scan():  # 붕괴 마그네타 대 거대 플레어 — 출발 L별 결과가 갈리는 자리
    for L in range(0, 400, 20):
        print(L, one(RING, L)[:2], one(RING0, L)[:2])


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    scan() if a[0] == 'scan' else show()
