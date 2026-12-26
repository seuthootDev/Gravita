# T161i 조석 거성(sim44).  사용: python t161i.py obj | scan y0 vx [a b s]
#  obj: 테스트 씬 T161i_TidalGiant 기대값(= ReplayRunner OBJ 줄). 조석 거성 (500,260)(플레어 없음) + 붕괴 블랙홀 (500,1100)(맵 밖 아래, 중력 거의 없음,
#       지평선 24 → 150 / 30초). 물방울 끝점 = 거성 아래 R·(1.5 → 2). 출발 (100,570) v (330,0) → 거성 중력에 휘어 Goal (900,130): 일찍 떠나면 꼬리 위로 지나 WIN, 늦게 떠나면 길어진 꼬리에 CORONA.
#       무효 = 원 + 태양 중력(길이 달라 MAP_OUT, 코로나 아님), 블랙홀 없음 = 원(WIN), 블랙홀이 처음부터 크면(위쪽, 지평선 750) frame 0에 삼킴 → 중력·코로나 없음.
#  eq는 t161a.py eq(붕괴·초강화 없는 배치 sim44 == sim42). 프레임 규약 = t161b eng().
import sys
import sim44
from t161b import CODE as _C, eng

CODE = {**_C, 10: 'CORONA', 4: 'MAP_OUT'}
SHIP = (100, 570); V0 = (330, 0)
CO = dict(p=(500, 1100), body0=24.0, body1=150.0, r0=100.0, r1=150.0, s0=1.0, s1=1.0, limit=30.0)
SU = dict(p=(500, 260), period=0.0, strong=True, hyper=True)
TG = dict(ship=SHIP, v0=V0, fuel=1.0, G=(900, 130), planets=[], wb=(0, 0, 1152, 648), sun=[SU], collapse=CO)
TGO = dict(TG, sun=[dict(SU, item='ability_off')])
TGN = dict({k: v for k, v in TG.items() if k != 'collapse'}, sun=[dict(SU, hyper=False)])
SW = dict(TG, ship=(100, 260), v0=(300, 0), collapse=dict(CO, p=(500, -600), body0=750.0, body1=750.0))  # frame 0 삼킴
SWN = dict(SW, collapse=dict(CO, p=(500, -600)))  # 같은 길, 삼킴 없음 = 코로나
OBJ = [('tgiant_early', TG, 0), ('tgiant_mid', TG, 600), ('tgiant_edge0', TG, 1292), ('tgiant_edge1', TG, 1293),
       ('tgiant_tail', TG, 1400), ('tgiant_ability_off', TGO, 1400), ('tgiant_no_hole', TGN, 1400),
       ('tgiant_swallowed', SW, 0), ('tgiant_not_swallowed', SWN, 0)]  # 1293~: 길어진 꼬리(m ≈ 1.87)가 길에 닿음


def one(lay, L):
    o = sim44.run(lay, [0], [0], L=L, maxf=7300)
    c = int(o['res'][0]); f = int(o['fr'][0])
    return CODE.get(c, c), eng(c, f), int(o['sw_f'][0])


def show(rows=None):
    for nm, lay, L in (rows or OBJ):
        print(nm, L, *one(lay, L))


def scan(y0=470, vx=330, a=0, b=1800, s=60):
    lay = dict(TG, ship=(100, int(y0)), v0=(int(vx), 0), G=(1050, int(y0)))
    prev = None
    for L in range(a, b, s):
        r = (one(lay, L)[0], one(dict(lay, sun=[dict(SU, item='ability_off')]), L)[0])
        if r != prev: print(L, r, one(lay, L))
        prev = r


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    scan(*(int(x) for x in a[1:])) if a[0] == 'scan' else show()
