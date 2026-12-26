# T161c 붕괴 웜홀(sim44).  사용: python t161c.py obj | scan
#  obj: 테스트 씬 T161c_Wormhole 기대값(= ReplayRunner OBJ 줄). 중력원 없음 + 붕괴 블랙홀 (950,560). 직선: 출발 → 입구(400,324) →
#       A(700,150) = Goal · B(700,40) = 맵 밖 · C(800,560) = 블랙홀 곁 → BLACK_HOLE. 블랙홀이 자라 C를 삼키면 C 칸 = 워프 없이 지나감.
#  eq는 t161a.py eq(붕괴·초강화 없는 배치 sim44 == sim42). 프레임 규약 = t161b eng().
import sys
import sim44
from t161b import CODE, eng

IN = dict(p=(400, 324), partner=1, off=(48, 0), alt=2, off_b=(48, 0), alt2=3, off_c=(48, 0), per=240, ph=0, hyper=True)
EX = lambda p: dict(p=p, partner=-1, exit=True, hyper=True)
CO = dict(p=(950, 560), body0=24.0, body1=200.0, r0=150.0, r1=260.0, s0=1e6, s1=3e6, limit=20.0)
CW = dict(ship=(110, 324), v0=(200, 0), fuel=1.0, G=(980, 150), planets=[], wb=(0, 0, 1152, 648),
          worm=[IN, EX((700, 150)), EX((700, 40)), EX((800, 560))], collapse=CO)
CWN = {k: v for k, v in CW.items() if k != 'collapse'}


def off(lay):
    return dict(lay, worm=[dict(lay['worm'][0], item='ability_off')] + lay['worm'][1:])


def one(lay, L):
    o = sim44.run(lay, [0], [0], L=L, maxf=7300)
    c = int(o['res'][0]); f = int(o['fr'][0])
    w = int(o['warped'][0])
    return CODE.get(c, c), eng(c, f) - (1 if w else 0), int(o['sw_f'][0]), w  # 워프한 줄은 엔진 − 1f(T145c 규약, 엔진으로 잼)


OBJ = [('cworm_a', CW, 0), ('cworm_b', CW, 40), ('cworm_c', CW, 120), ('cworm_edge_a', CW, 4), ('cworm_edge_b', CW, 5),
       ('cworm_edge_b2', CW, 84), ('cworm_edge_c', CW, 85), ('cworm_ability_off', off(CW), 120),
       ('cworm_swallowed', CW, 640), ('cworm_no_hole', CWN, 640)]  # 640: C 칸, C는 710f에 삼켜짐(출발 뒤)


def show(rows=OBJ):
    for nm, lay, L in rows:
        print(nm, L, *one(lay, L))


def scan(a=0, b=1000, s=10, lay=CW):
    for L in range(a, b, s):
        print(L, one(lay, L), one(CWN, L)[:2])


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    scan(*(int(x) for x in a[1:])) if a[0] == 'scan' else show()
