# T136b 강화판 B(sim35).  사용: python t136b.py eq [seed 수] | obj | orig
#  eq:  강화판 B 없는 배치(t136a eq와 같은 표 + T136a 강화판 A 배치)에서 sim35 == sim34(비트까지).
#  obj: 테스트 씬 기대값(= ReplayRunner OBJ 줄). 원본 T23_Pulsar·T74_Belt·T58_Sun 배치에서 오브젝트만 강화판으로:
#       T136b_MsPulsar(밀리초 펄서), T136b_Solar(태양풍 폭풍), T136b_Giant(청색 거성). orig = 같은 배치 원본(sim34, OBJ 옛 줄 확인).
#  프레임 규약(t58): 엔진 frames = Goal WIN fr · MAP_OUT/HEAT/CORONA fr − 1 · 몸 충돌 fr + 1 · TIMEOUT 7200.
import sys, numpy as np
import sim34, sim35
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 8: 'HEAT', 10: 'CORONA', 5: 'PULSAR_COLLISION'}
PUL = dict(ship=(120, 190), v0=(160, 0), fuel=1.0, G=(1030, 190), pulsar=[dict(p=(576, 330), on=2.0, off=5.0, phase=0.0, strong=True)])
SOL = dict(ship=(111, 324), v0=(150, 0), fuel=1.0, G=(821, 331), planets=[], wind=[dict(p=(420, 324), size=(300, 120), ang=0.0, strong=True)])
GSUN = dict(p=(576, 324), period=4.0, on=1.2, phase=0.0, strong=True)
GIA = dict(ship=(110, 100), v0=(300, 0), fuel=1.0, G=(527, 571), sun=[GSUN])


def off(lay, key):  # 능력 무효 아이템을 강화판에 건 배치
    return dict(lay, **{key: [dict(o, item='ability_off') for o in lay[key]]})


def orig(lay, key):  # 같은 배치 원본
    return dict(lay, **{key: [{k: v for k, v in o.items() if k != 'strong'} for o in lay[key]]})


# (이름, 배치, L(출발 프레임), 추진 [A, B], run 인자) — 엔진 OBJ 줄 이름과 같다
OBJ = [('ms_pulsar_window', PUL, 120, [0, 0], {}), ('ms_pulsar_launch0', PUL, 0, [0, 0], {}),
       ('ms_pulsar_ability_off', off(PUL, 'pulsar'), 120, [0, 0], {}),
       ('solar_tail', SOL, 0, [0, 0], {}), ('solar_ability_off', off(SOL, 'wind'), 0, [0, 0], {}),
       ('solar_cap', dict(SOL, vmax=200.0), 0, [0, 0], {}),
       ('blue_giant_calm', GIA, 0, [0, 0], {}), ('blue_giant_ability_off', off(GIA, 'sun'), 0, [0, 0], {}),
       ('blue_giant_flare', GIA, 160, [0, 0], {})]


def eng(c, f):
    return 7200 if c == 0 else (f if c == 1 else (f - 1 if c in (4, 8, 10) else f + 1))


def show(sim, rows):
    for nm, lay, L, AB, kw in rows:
        o = sim.run(lay, [max(AB[0], L)], [max(AB[1], L)], L=L, maxf=7300, **kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(nm, CODE.get(c, c), 'engine', eng(c, f), 'wind', int(o['wind_f'][0]), 'peak', round(float(o['peak'][0]), 1))


def eq(seed=0, cnt=20):
    import t106, t110a, t110b, t118a, t136a
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    import t127a_lay, t127b_lay, t127c_lay, t127d_lay
    for m in (t127a_lay, t127b_lay, t127c_lay, t127d_lay):
        todo.append((m.__name__ + '1', m.main1(), 0, {}))
    for nm, lay, _AB in t136a.OBJ:
        todo.append((nm, lay, 0, {}))
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            bad = t106.same(sim34.run(lay, A, B, **kw), sim35.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES + t110b.CASES + t118a.CASES:
        for Ls in range(max(0, L - 30), L + 31, 6):
            bad = t106.same(t118a.one(lay, Ls, hold, kw, sim34), t118a.one(lay, Ls, hold, kw, sim35)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'obj': show(sim35, OBJ)
    elif a[0] == 'orig':
        show(sim34, [(nm, orig(lay, k), L, AB, kw) for (nm, lay, L, AB, kw), k in
                     zip(OBJ, ['pulsar'] * 3 + ['wind'] * 3 + ['sun'] * 3)])
