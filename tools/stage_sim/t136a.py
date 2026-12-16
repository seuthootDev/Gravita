# T136a 강화판 A(sim34).  사용: python t136a.py eq [seed 수] | obj
#  eq:  강화판 없는 배치(t106 표 + 무작위 kitchen + T110a/b·T118a 표 + 테서랙트 81~84)에서 sim34 == sim33(비트까지).
#  obj: 테스트 씬 기대값(= ReplayRunner OBJ 줄). T30_Fire·T30_Ice·T23_Reflector 배치에서 원본 → 강화판만 바꿈:
#       T136a_Lava(용암 M, (576,380)), T136a_Ln2(액체질소 S), T136a_Boost(가속 반사판). 원본 = 같은 배치 sim33 값(T30·T23 OBJ 줄).
#  프레임 규약(t30): 엔진 frames = Goal WIN fr · MAP_OUT/HEAT fr − 1 · 몸 충돌 fr + 1 · TIMEOUT 7200.
import sys, numpy as np
import sim33, sim34
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 8: 'HEAT'}
P = (576, 380)
LAVA = dict(ship=(110, 270), v0=(250, 0), fuel=2.0, G=(682, 527), planets=[dict(p=P, cls=1, ab='fire', strong=True)])
LN2 = dict(ship=(110, 270), v0=(210, 0), fuel=2.0, G=(782, 590), planets=[dict(p=P, cls=0, ab='ice', strong=True)])
BOOST = dict(ship=(140, 120), v0=(150, 110), fuel=1.0, G=(702, 140), refl=[dict(p=(560, 450), ang=-0.25, len=200, boost=True)], vmax=250.0)


def off(lay, key):  # 능력 무효 아이템을 강화판에 건 배치
    o = dict(lay)
    if key == 'refl':
        o['refl'] = [dict(r, item='ability_off') for r in lay['refl']]
    else:
        o['planets'] = [dict(p, item='ability_off') for p in lay['planets']]
    return o


# (이름, 배치, 추진 [A, B]) — 엔진 OBJ 줄 이름과 같다
OBJ = [('lava_orbit_heat', LAVA, [0, 0]), ('lava_ability_off', off(LAVA, 'pl'), [0, 0]), ('lava_fast_pass', LAVA, [0, 90]),
       ('ln2_drag', LN2, [0, 0]), ('ln2_ability_off', off(LN2, 'pl'), [0, 0]),
       ('boost_bounce', BOOST, [0, 0]), ('boost_ability_off', off(BOOST, 'refl'), [0, 0]), ('boost_cap', BOOST, [0, 60])]


def eng(c, f):
    return 7200 if c == 0 else (f if c == 1 else (f - 1 if c in (4, 8) else f + 1))


def obj():
    for nm, lay, AB in OBJ:
        o = sim34.run(lay, [AB[0]], [AB[1]], L=0, maxf=7300)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(nm, CODE.get(c, c), 'engine', eng(c, f), 'peak_heat', round(float(o['peak_heat'][0]), 3), 'frost', int(o['frost_f'][0]),
              'bounces', int(o['bounces'][0]), 'peak', round(float(o['peak'][0]), 1))


def eq(seed=0, cnt=20):
    import t106, t110a, t110b, t118a
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    import t127a_lay, t127b_lay, t127c_lay, t127d_lay
    for m in (t127a_lay, t127b_lay, t127c_lay, t127d_lay):
        todo.append((m.__name__ + '1', m.main1(), 0, {}))
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            bad = t106.same(sim33.run(lay, A, B, **kw), sim34.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES + t110b.CASES + t118a.CASES:
        for Ls in range(max(0, L - 30), L + 31, 6):
            bad = t106.same(t118a.one(lay, Ls, hold, kw, sim33), t118a.one(lay, Ls, hold, kw, sim34)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'obj': obj()
