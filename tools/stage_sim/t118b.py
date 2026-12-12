# T118b 기믹 설치탄(sim31).  사용: python t118b.py [eq [seed 수] | obj | scan | path 이름]
#  eq : 설치탄이 없는 배치(t106 cases + kitchen + T110a·T110b·T118a 테스트 표)에서 sim31 == sim30(출력 전 키, trace 포함 비트까지).
#  obj: 테스트 씬(scenes/tests/objects/T118b_*.tscn) 시뮬 결과. 엔진 ReplayRunner OBJ 줄과 결과·프레임이 같아야 한다(t110a.engine_frames).
import sys, numpy as np
import sim30, sim31
import t110a, t110b, t118a

CODE = t110a.CODE
ef = t110a.engine_frames

# 공통: 설치탄 포대 (576,600) 위로 reach 200 → 착탄 점 (576,400), period 480. 착탄 나이 73 → 켜짐 = 나이 73~312.
#  우주선 (150,400) → 오른쪽 240(추진 없음). 출발 0 = 프레임 약 84~130에 착탄 자리를 지남(켜짐 안) / 출발 300 = 꺼진 뒤(그대로 직진).
DT_ = dict(p=(576, 600), kind='deploy', aim=-90.0, reach=200.0, period=480)
BASE = dict(ship=(150, 400), v0=(240, 0), fuel=1.0, wb=(0, 0, 1152, 648))
MAG = dict(BASE, turret=[dict(DT_, dep=dict(kind='mag', r=90.0, spin=1))], G=(703, 540))
WIND = dict(BASE, turret=[dict(DT_, dep=dict(kind='wind', size=(240, 140), ang=-90.0))], G=(995, 282))
STORM = dict(BASE, turret=[dict(DT_, dep=dict(kind='storm', r=40.0))], G=(1053, 400))
OFF = lambda lay: dict(lay, turret=[dict(lay['turret'][0], item='ability_off')])
CASES = [  # 이름, 배치, L, 추진 길이(None = 없음), 그 밖
    ('dep_mag_on', MAG, 0, None, {}),
    ('dep_mag_late', MAG, 300, None, {}),
    ('dep_mag_ends_inside', MAG, 210, None, {}),
    ('dep_mag_ability_off', OFF(MAG), 0, None, {}),
    ('dep_wind_on', WIND, 0, None, {}),
    ('dep_wind_late', WIND, 300, None, {}),
    ('dep_wind_ability_off', OFF(WIND), 0, None, {}),
    ('dep_storm_on', STORM, 0, None, {}),
    ('dep_storm_late', STORM, 300, None, {}),
    ('dep_storm_ability_off', OFF(STORM), 0, None, {}),
    ('dep_storm_shield', STORM, 0, None, dict(ship_items=('shield',))),
]


def one(lay, L, hold, kw, mod=sim31):
    A, B = (L, L + hold) if hold else (0, 0)
    return mod.run(lay, [A], [B], L=L, maxf=7300, **kw)


def obj():
    for name, lay, L, hold, kw in CASES:
        o = one(lay, L, hold, kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(name, CODE.get(c, c), 'sim_fr', f, 'engine', ef(c, f), 'geo', int(o['geo_f'][0]), 'wind', int(o['wind_f'][0]),
              'shield', int(o['shield_f'][0]))


def path(name):
    lay = dict([(c[0], c[1]) for c in CASES])[name]
    lay = {k: v for k, v in lay.items() if k != 'G'}
    o = sim31.run(lay, [0], [0], L=0, maxf=900, trace=True)
    tr = o['tr']
    print(CODE.get(int(o['res'][0])), int(o['fr'][0]))
    if tr is not None:
        for i in range(0, len(tr), 15):
            print(i, np.round(tr[i], 1))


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
            bad = t106.same(sim30.run(lay, A, B, **kw), sim31.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES + t110b.CASES + t118a.CASES:
        for Ls in range(max(0, L - 30), L + 31, 3):
            bad = t106.same(t118a.one(lay, Ls, hold, kw, sim30), t118a.one(lay, Ls, hold, kw, sim31)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo) + len(t110a.CASES) + len(t110b.CASES) + len(t118a.CASES), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'path': path(a[1])
    else: obj()
