# T110b 빙결탄 + 아군 급유선(sim29).  사용: python t110b.py [eq [seed 수] | obj | scan]
#  eq : 새 종류가 없는 배치(t106 cases + kitchen + T110a 테스트 표)에서 sim29 == sim28(출력 전 키, trace 포함 비트까지) + frz_n·frz_f·cap_n 0.
#  obj: 테스트 씬(scenes/tests/objects/T110b_*.tscn) 시뮬 결과. 엔진 ReplayRunner OBJ 줄과 결과·프레임·freezes·frozen·caps가 같아야 한다.
#   프레임 비교: Goal WIN = 시뮬 fr, LASER·HAZARD·MAP_OUT = fr − 1(t110a와 같음).
import sys, numpy as np
import sim28, sim29
import t110a

CODE = t110a.CODE

# 빙결: 우주선 (201,324) → 오른쪽 200 px/s(추진 없음). 빙결 포대 (400,600) 위로 reach 400, 위상 0 → 프레임 30에 발사, 260 px/s로 위로.
#  레이저 포대(씬 노드 Laser) (800,600) 위로 reach 520: 안 맞으면 빔 켜지기 전에 지나가고, 맞아 30f 늦으면 빔에 걸린다("시간을 잃음").
FT = dict(p=(400, 600), kind='freeze', aim=-90.0, reach=400.0, phase=0.0)
FL = dict(p=(800, 600), kind='laser', aim=-90.0, reach=520.0, phase=70/60)  # 씬 phase_seconds 1.1666667 → round = 70
FREEZE = dict(ship=(201, 324), v0=(200, 0), fuel=1.0, G=(1051, 324), turret=[FT])
# 급유: 우주선 (150,420) → 오른쪽 150, 연료 1초 꾹. 급유선 (448,640) 위로 reach 400, 주기 300 → 프레임 30에 캡슐, 180 px/s.
#  잡으면 연료 +0.25초 → 더 빨라져 일찍 Goal. 못 잡으면 연료 1초뿐.
TT = dict(p=(448, 640), kind='tanker', aim=-90.0, reach=400.0, phase=0.0)
TANK = dict(ship=(150, 420), v0=(150, 0), fuel=1.0, G=(1051, 420), turret=[TT])
HOLD = 400
LF = 30; LD = 0; LC = 20; LM = 0  # scan으로 고른 출발 프레임
CASES = [  # 이름, 배치, L, 추진 길이(None = 없음), 그 밖
    ('freeze_hit', FREEZE, LF, None, {}),
    ('freeze_dodge', FREEZE, LD, None, {}),
    ('freeze_shield', FREEZE, LF, None, dict(ship_items=('shield',))),
    ('freeze_ability_off', dict(FREEZE, turret=[dict(FT, item='ability_off')]), LF, None, {}),
    ('freeze_late_laser', dict(FREEZE, turret=[FT, FL]), LF, None, {}),
    ('freeze_dodge_laser', dict(FREEZE, turret=[FT, FL]), LD, None, {}),
    ('cap_catch', TANK, LC, HOLD, {}),
    ('cap_miss', TANK, LM, HOLD, {}),
]


def one(lay, L, hold, kw, mod=sim29):
    A, B = (L, L + hold) if hold else (0, 0)
    return mod.run(lay, [A], [B], L=L, maxf=7300, **kw)


def obj():
    for name, lay, L, hold, kw in CASES:
        o = one(lay, L, hold, kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(name, CODE.get(c, c), 'sim_fr', f, 'engine', t110a.engine_frames(c, f), 'freezes', int(o['frz_n'][0]), 'frozen', int(o['frz_f'][0]),
              'caps', int(o['cap_n'][0]), 'shield_f', int(o['shield_f'][0]), 'fuel', round(float(o['fuel'][0]), 3))


def scan():
    for nm, lay, hold in [('freeze', FREEZE, None), ('freeze+laser', dict(FREEZE, turret=[FT, FL]), None), ('tank', TANK, HOLD)]:
        row = []
        for L in range(0, 241, 10):
            o = one(lay, L, hold, {})
            row.append('%d:%s/%d/%d/%d' % (L, CODE.get(int(o['res'][0])), int(o['fr'][0]) - L, int(o['frz_n'][0]), int(o['cap_n'][0])))
        print(nm, ' '.join(row))


def eq(seed=0, cnt=40):
    import t106
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            o9 = sim29.run(lay, A, B, **kw); extra = [k for k in ('frz_n', 'frz_f', 'cap_n') if o9.pop(k).any()]
            bad = t106.same(sim28.run(lay, A, B, **kw), o9) + extra; tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES:  # 포대(레이저·봉인탄) 배치
        for Ls in range(max(0, L - 30), L + 31, 3):
            a, b = one(lay, Ls, hold, kw, sim28), one(lay, Ls, hold, kw, sim29); tot += 1
            extra = [k for k in ('frz_n', 'frz_f', 'cap_n') if b.pop(k).any()]
            bad = t106.same(a, b) + extra
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo) + len(t110a.CASES), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'scan': scan()
    else: obj()
