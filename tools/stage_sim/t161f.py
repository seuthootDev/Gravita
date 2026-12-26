# T161f 강착류 띠(sim44).  사용: python t161f.py obj | path [이름]
#  obj: 테스트 씬 T161f_AccretionBand 기대값(= ReplayRunner OBJ 줄). 강착류 띠 (420,330) 길이 520 폭 120(→ 오른쪽),
#       붕괴 블랙홀 (420,1100)(맵 밖 아래, 지평선 24 → 150 / 30초) → 띠가 아래로 휜 호(곡률 360, 중심 (420,690)).
#       추진 없음. 휜 띠 = 접선 가속이 아래로 휘어 데려가 Goal, 블랙홀 없음 = 곧은 띠(다른 길), 무효 = 바람 없음,
#       블랙홀이 위 = 띠가 위로 휨, 블랙홀이 처음부터 크면(위 (420,−560), 지평선 700) frame 0에 삼킴 → 바람 없음.
#  eq는 t161a.py eq(붕괴·초강화 없는 배치 sim44 == sim42). 프레임 규약 = t161b eng().
import sys
import sim44
from t161b import CODE as _C, eng

CODE = {**_C, 4: 'MAP_OUT'}
SHIP = (100, 500); V0 = (150, -130)
CO = dict(p=(420, 1100), body0=24.0, body1=150.0, r0=100.0, r1=150.0, s0=1.0, s1=1.0, limit=30.0)
WBH = dict(p=(420, 330), size=(520, 120), ang=0.0, hyper=True)
G = (713, 80)
AB = dict(ship=SHIP, v0=V0, fuel=1.0, G=G, planets=[], wb=(0, 0, 1152, 648), wind=[WBH], collapse=CO)
ABO = dict(AB, wind=[dict(WBH, item='ability_off')])
ABN = dict({k: v for k, v in AB.items() if k != 'collapse'})
ABU = dict(AB, collapse=dict(CO, p=(420, -560)))  # 블랙홀 위 = 위로 휨
SW = dict(AB, collapse=dict(CO, p=(420, -560), body0=700.0, body1=700.0))  # frame 0 삼킴
OBJ = [('accband_bend', AB, 0), ('accband_late', AB, 300), ('accband_ability_off', ABO, 0), ('accband_no_hole', ABN, 0),
       ('accband_up', ABU, 0), ('accband_swallowed', SW, 0)]


def one(lay, L):
    o = sim44.run(lay, [0], [0], L=L, maxf=7300)
    c = int(o['res'][0]); f = int(o['fr'][0])
    return CODE.get(c, c), eng(c, f), int(o['sw_f'][0])


def show(rows=None):
    for nm, lay, L in (rows or OBJ):
        print(nm, L, *one(lay, L))


def path(name='accband_bend'):
    nm, lay, L = [r for r in OBJ if r[0] == name][0]
    o = sim44.run(lay, [0], [0], L=L, maxf=900, trace=True)
    for i, t in enumerate(o['tr']):
        if i % 15 == 0: print(i, *(round(float(v[0]), 1) for v in t[:4]))


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    path(*a[1:]) if a[0] == 'path' else show()
