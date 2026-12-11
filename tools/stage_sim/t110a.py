# T110a 레이저 포대 + 추진 봉인탄(sim28).  사용: python t110a.py [eq [seed 수] | obj]
#  eq : 포대 없는 배치(t106 cases + kitchen)에서 sim28 == sim27(출력 전 키, trace 포함 비트까지) + seal_n 0.
#  obj: 테스트 씬(scenes/tests/objects/T110a_*.tscn) 시뮬 결과. 엔진 ReplayRunner OBJ 줄과 결과·프레임·locked·seals가 같아야 한다.
#   프레임 비교: Goal WIN = 시뮬 fr, LASER·포대 몸체(HAZARD, 기하 판정)·MAP_OUT = fr − 1.
import sys, numpy as np
import sim27, sim28

CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 6: 'HAZARD', 15: 'LASER'}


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
            o8 = sim28.run(lay, A, B, **kw); sn = o8.pop('seal_n')
            bad = t106.same(sim27.run(lay, A, B, **kw), o8) + (['seal_n'] if sn.any() else []); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    print('cases', len(todo), 'runs', tot, 'fails', fails)


# 레이저: 우주선 (201,324) → 오른쪽 200 px/s, 포대 (500,600) 위로(-90°) reach 520 → 빔 x=500, y 582~80. 위상 0: 발사 프레임 60~89(240 주기).
#  출발 0 = 빔이 켜졌을 때 지남 → LASER / 출발 60 = 꺼진 뒤 지남 → WIN / 보호막·능력 무효 = WIN / 포대를 길 위로(500,330) = 몸체 HAZARD.
#  피날레(T110a_Laser 씬의 FinaleZone (420,324) r 30, ride): 출발 0이어도 진입 뒤 포대가 멈춰 WIN(arrived).
LT = dict(p=(500, 600), kind='laser', aim=-90.0, reach=520.0, phase=0.0)
LASER = dict(ship=(201, 324), v0=(200, 0), fuel=1.0, G=(900, 324), turret=[LT])
FIN = dict(p=(420, 324), r=30, vmax=900.0)
# 봉인탄: 우주선 (150,420) → 오른쪽 150, 꾹(연료 3초). 포대 (448,640) 위로 reach 400, 위상 0 → 프레임 30에 발사, 260 px/s로 위로.
#  출발 0 = 탄이 우주선과 만남 → 60프레임 잠김(그동안 덜 빨라져 늦게 Goal) / 출발 100 = 탄이 먼저 지나감 → 잠김 0 / 보호막 = 보호막이 대신 깨짐 / 능력 무효 = 잠김 0.
ST = dict(p=(448, 640), kind='shell', aim=-90.0, reach=400.0, phase=0.0)
SHELL = dict(ship=(150, 420), v0=(150, 0), fuel=3.0, G=(1051, 420), turret=[ST])
HOLD = 400
CASES = [  # 이름, 배치, L, 추진 길이(L 기준, None = 없음), 그 밖
    ('laser_off_pass', LASER, 60, None, {}),
    ('laser_on_fail', LASER, 0, None, {}),
    ('laser_shield', LASER, 0, None, dict(ship_items=('shield',))),
    ('laser_ability_off', dict(LASER, turret=[dict(LT, item='ability_off')]), 0, None, {}),
    ('laser_body_hit', dict(LASER, turret=[dict(LT, p=(500, 330))]), 60, None, {}),
    ('laser_finale_stops', dict(LASER, fin=FIN), 0, None, {}),
    ('shell_hit_lock', SHELL, 0, HOLD, {}),
    ('shell_dodge', SHELL, 100, HOLD, {}),
    ('shell_shield', SHELL, 0, HOLD, dict(ship_items=('shield',))),
    ('shell_ability_off', dict(SHELL, turret=[dict(ST, item='ability_off')]), 0, HOLD, {}),
]


def engine_frames(code, fr):
    if code == 0: return 7200
    return fr if code == 1 else (fr - 1 if code in (4, 6, 8, 10, 11, 14, 15) else fr + 1)


def obj():
    for name, lay, L, hold, kw in CASES:
        A, B = (L, L + hold) if hold else (0, 0)
        o = sim28.run(lay, [A], [B], L=L, maxf=7300, **kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(name, CODE.get(c, c), 'sim_fr', f, 'engine', engine_frames(c, f), 'locked', int(o['lock_f'][0]), 'seals', int(o['seal_n'][0]),
              'shield_f', int(o['shield_f'][0]), 'fin_f', int(o['fin_f'][0]), 'fuel', round(float(o['fuel'][0]), 3))


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    else: obj()
