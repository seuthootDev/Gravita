# T161e 빨려 드는 혜성(sim44).  사용: python t161e.py obj | scan [a b s]
#  obj: 테스트 씬 T161e_Comet 기대값(= ReplayRunner OBJ 줄). 중력 거의 없는 붕괴 블랙홀 (800,480) + 빨려 드는 혜성 하나(출발점 (800,-150), 주기 8초).
#       직선 출발 (100,150) → Goal (1050,150): 출발 박자에 따라 몸(HAZARD)·꼬리(COMET)·틈(WIN). 지평선이 자라면 나선이 짧아져 늦은 출발은 WIN.
#  eq는 t161a.py eq(붕괴·초강화 없는 배치 sim44 == sim42). 프레임 규약 = t161b eng().
import sys
import sim44
from t161b import CODE as _C, eng

CODE = {**_C, 6: 'HAZARD', 18: 'COMET'}
CO = dict(p=(800, 480), body0=24.0, body1=300.0, r0=150.0, r1=260.0, s0=1.0, s1=1.0, limit=30.0)
CM = dict(p=(800, -150), v=(0.0, 0.0), period=8.0, phase=0.0, spin=0.3, hyper=True)
CC = dict(ship=(100, 150), v0=(200, 0), fuel=1.0, G=(1050, 150), planets=[], wb=(0, 0, 1152, 648), comet=[CM], collapse=CO)
CCN = dict({k: v for k, v in CC.items() if k != 'collapse'}, comet=[dict(CM, hyper=False)])
CCO = dict(CC, comet=[dict(CM, item='ability_off')])
CCG = dict(CC, collapse=dict(CO, body1=24.0))  # 지평선이 자라지 않음(비교: 삼킴 없음)
OBJ = [('ccomet_body', CC, 0), ('ccomet_head_edge', CC, 10), ('ccomet_tail_edge0', CC, 12), ('ccomet_tail', CC, 100),
       ('ccomet_tail_edge1', CC, 144), ('ccomet_gap', CC, 145), ('ccomet_open', CC, 300), ('ccomet_ability_off', CCO, 100),
       ('ccomet_swallow_edge0', CC, 1036), ('ccomet_swallow_edge1', CC, 1037), ('ccomet_swallowed', CC, 1100),
       ('ccomet_no_grow', CCG, 1100), ('ccomet_no_hole', CCN, 100)]  # 1037~: 지평선이 머리를 먼저 삼켜 꼬리가 길에 못 닿음


def one(lay, L):
    o = sim44.run(lay, [0], [0], L=L, maxf=7300)
    c = int(o['res'][0]); f = int(o['fr'][0])
    return CODE.get(c, c), eng(c, f), int(o['sw_f'][0])




def show(rows=OBJ):
    for nm, lay, L in rows:
        print(nm, L, *one(lay, L))


def scan(a=0, b=1500, s=10):
    prev = None
    for L in range(a, b, s):
        r = (one(CC, L)[0], one(CCO, L)[0])
        if r != prev: print(L, r, one(CC, L), one(CCO, L))
        prev = r


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    scan(*(int(x) for x in a[1:])) if a[0] == 'scan' else show()
