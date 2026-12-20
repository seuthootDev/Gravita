# T145a 강화판 E(sim38).  사용: python t145a.py eq [seed 수] | obj | orig
#  eq:  강화판 E 없는 배치(t141b eq 표 + T141b 강화판 D 배치 + T80 제트 배치)에서 sim38 == sim37(비트까지).
#  obj: 테스트 씬 기대값(= ReplayRunner OBJ 줄). T145a_BlueStrong·T145a_Super·T145a_TgfStrong = T80 배치 + strong.
#       orig = 같은 배치 원본(sim37).
#  프레임 규약(t58): 엔진 frames = Goal WIN fr · MAP_OUT/JET fr − 1 · 몸 충돌 fr + 1 · TIMEOUT 7200.
import sys, numpy as np
import sim37, sim38
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 11: 'JET'}
BP = dict(p=(400, 324), cls=1, ab='blue', dir=0.0, strong=True)
BLUE = dict(ship=(460, 324), v0=(380, 0), fuel=1.0, G=(1000, 324), planets=[BP])
GP = dict(p=(576, 470), cls=1, ab='giant', dir=-90.0, phase=0.0, strong=True)
GIANT = dict(ship=(110, 250), v0=(200, 0), fuel=1.0, G=(792, 600), planets=[GP])
TP = dict(p=(400, 324), cls=1, ab='tgf', phase=0.0, strong=True)
TGF = dict(ship=(480, 324), v0=(300, 0), fuel=1.5, G=(1000, 324), planets=[TP])
HOLD = 400


def off(lay):  # 능력 무효 아이템을 강화판에 건 배치
    return dict(lay, planets=[dict(o, item='ability_off') for o in lay['planets']])


def orig(lay):  # 같은 배치 원본
    return dict(lay, planets=[{k: v for k, v in o.items() if k != 'strong'} for o in lay['planets']])


def ship(lay, **kw):
    return dict(lay, **kw)


# (이름, 배치, L(출발 프레임), 꾹 길이(None = 안 밂), ship_items) — 엔진 OBJ 줄 이름과 같다
BLUE_SLOW = ship(BLUE, v0=(300, 0))
OBJ = [('blue_strong_push', BLUE_SLOW, 60, None, ()), ('blue_strong_wide', ship(BLUE_SLOW, ship=(460, 347)), 60, None, ()),
       ('blue_strong_ability_off', off(BLUE_SLOW), 60, None, ()),
       ('super_off_pass', GIANT, 60, None, ()), ('super_reach', ship(GIANT, ship=(110, 170)), 120, None, ()),
       ('super_shield', ship(GIANT, ship=(110, 170)), 120, None, ('shield',)), ('super_ability_off', off(ship(GIANT, ship=(110, 170))), 120, None, ()),
       ('tgf_strong_lock', TGF, 0, HOLD, ()), ('tgf_strong_wide', TGF, 216, HOLD, ()), ('tgf_strong_ability_off', off(TGF), 216, HOLD, ())]


def eng(c, f):
    return 7200 if c == 0 else (f if c == 1 else (f - 1 if c in (4, 8, 10, 11, 18, 19) else f + 1))


def one(sim, lay, L, hold, items=()):
    A, B = (L, L + hold) if hold else (0, 0)
    o = sim.run(lay, [A], [B], L=L, maxf=7300, ship_items=items)
    c = int(o['res'][0]); f = int(o['fr'][0])
    return CODE.get(c, c), eng(c, f), int(o['jet_f'][0]), int(o['lock_f'][0])


def show(sim, rows):
    for nm, lay, L, hold, items in rows:
        r = one(sim, lay, L, hold, items)
        print(nm, r[0], 'engine', r[1], 'jetf', r[2], 'locked', r[3])


def eq(seed=0, cnt=20):
    import t106, t110a, t110b, t118a, t136a, t136b, t141a, t141b, t80
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    import t127a_lay, t127b_lay, t127c_lay, t127d_lay
    for m in (t127a_lay, t127b_lay, t127c_lay, t127d_lay):
        todo.append((m.__name__ + '1', m.main1(), 0, {}))
    for nm, lay, _AB in t136a.OBJ:
        todo.append((nm, lay, 0, {}))
    for nm, lay, L, _AB, kw in t136b.OBJ:
        todo.append((nm, lay, L, kw))
    for nm, lay, L, _AB in t141a.OBJ + t141b.OBJ:
        todo.append((nm, lay, L, {}))
    for nm, lay, L, _h, kw in t80.CASES:
        todo.append((nm, lay, L, kw))
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            bad = t106.same(sim37.run(lay, A, B, **kw), sim38.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES + t110b.CASES + t118a.CASES:
        for Ls in range(max(0, L - 30), L + 31, 6):
            bad = t106.same(t118a.one(lay, Ls, hold, kw, sim37), t118a.one(lay, Ls, hold, kw, sim38)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'obj': show(sim38, OBJ)
    elif a[0] == 'orig': show(sim37, [(nm, orig(lay), L, h, it) for nm, lay, L, h, it in OBJ])
