# T161g 검은 요정(sim44).  사용: python t161g.py obj | fuel
#  obj: 테스트 씬 T161g_BlackSprite 기대값(= ReplayRunner OBJ 줄). T145b_SpriteGiant 배치(행성 (576,220) cls 1 부채꼴 아래,
#       출발 (110,400) v (100,0), 연료 0.4, 해법 추진 SOL) + 검은 요정(hyper) + 붕괴 블랙홀 (576,1100)(맵 밖, 영향권이 맵에 안 닿음).
#       급유 길 = 거대 요정보다 이른 HEAT, 머묾, 무효(= 능력 꺼짐), 블랙홀 없음(= 같음), 스침, 삼킴(블랙홀을 위로·지평선 700 → frame 0).
#  eq는 t161a.py eq(붕괴·초강화 없는 배치 sim44 == sim42). 프레임 규약 = t161b eng().
import sys
import sim44
from t161b import CODE as _C, eng

CODE = {**_C, 4: 'MAP_OUT', 8: 'HEAT'}
SP = dict(p=(576, 220), cls=1, ab='sprite', fan=90, strong=True, hyper=True)
CO = dict(p=(576, 1100), body0=24.0, body1=150.0, r0=100.0, r1=150.0, s0=1.0, s1=1.0, limit=30.0)
AB = dict(ship=(110, 400), v0=(100, 0), fuel=0.4, G=(324, 78), planets=[SP], wb=(0, 0, 1152, 648), collapse=CO)
SOL = [0, 24, 194, 9999]
LING = dict(AB, ship=(576, 420), v0=(135, 0))
OFF = dict(AB, planets=[dict(SP, item='ability_off')])
NOH = {k: v for k, v in AB.items() if k != 'collapse'}
GIANT = dict(AB, planets=[{k: v for k, v in SP.items() if k != 'hyper'}])
SW = dict(LING, collapse=dict(CO, p=(576, -400), body0=700.0, body1=700.0))
# (이름, 배치, L, 추진 [A, B, A2, B2] 또는 None)
OBJ = [('bsprite_refuel', AB, 0, SOL), ('bsprite_linger', LING, 0, None), ('bsprite_ability_off', OFF, 0, SOL),
       ('bsprite_no_hole', NOH, 0, SOL), ('bsprite_swallowed', SW, 0, None)]


def one(lay, L, th, trace=False):
    th = th or [0, 0, 0, 0]
    o = sim44.run(lay, [th[0]], [th[1]], L=L, A2=[th[2]], B2=[th[3]], maxf=7300, trace=trace)
    c = int(o['res'][0]); f = int(o['fr'][0])
    return CODE.get(c, c), eng(c, f), int(o['sw_f'][0]), int(o['sprite_f'][0]), round(float(o['fuel'][0]), 3), o


def show(rows=None):
    for nm, lay, L, th in (rows or OBJ):
        print(nm, *one(lay, L, th)[:5])


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'obj':
        show()
    else:  # 거대 요정과 나란히(같은 길)
        show([('giant_refuel', GIANT, 0, SOL), ('giant_linger', dict(GIANT, ship=(576, 420), v0=(135, 0)), 0, None)])
