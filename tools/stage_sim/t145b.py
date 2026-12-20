# T145b 강화판 F(sim39).  사용: python t145b.py eq [seed] [수] | obj | orig
#  eq:  강화판 F 없는 배치(t145a eq 표 + T145a 강화판 E 배치)에서 sim39 == sim38(비트까지).
#  obj: 테스트 씬 기대값(= ReplayRunner OBJ 줄). T145b_SpriteGiant = T58 배치, T145b_Flare = T91 Ring 배치(위상 10초 = 셋째 차례가 출발 무렵),
#       T145b_Magtail = T42 배치 + 꼬리. orig = 같은 배치 원본(sim38).
#  프레임 규약(t58): 엔진 frames = Goal WIN fr · MAP_OUT/SGR/FLARE fr − 1 · 몸 충돌·HEAT fr + 1 · TIMEOUT 7200.
import sys, numpy as np
import sim38, sim39
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 8: 'HEAT', 14: 'SGR', 20: 'FLARE'}
SP = dict(p=(576, 220), cls=1, ab='sprite', fan=90, strong=True)
SPRL = dict(ship=(110, 400), v0=(100, 0), fuel=0.4, G=(324, 78), planets=[SP])
LING = dict(SPRL, ship=(576, 420), v0=(135, 0))
MP = dict(p=(576, 324), cls=0, ab='magnetar', spin=-1, phase=10.0, strong=True)
RING = dict(ship=(176, 194), v0=(300, 0), fuel=1.0, G=(960, 347), planets=[MP])
TP = dict(p=(576, 380), cls=0, ab='mag', spin=1, tail=-90.0, strong=True)
TAIL = dict(ship=(110, 250), v0=(210, 0), fuel=2.0, G=(296, 386), planets=[TP])


def off(lay):
    return dict(lay, planets=[dict(o, item='ability_off') for o in lay['planets']])


def orig(lay):
    return dict(lay, planets=[{k: v for k, v in o.items() if k != 'strong'} for o in lay['planets']])


def ship(lay, **kw):
    return dict(lay, **kw)


# (이름, 배치, L, 추진 [A, B, A2, B2] 또는 None, ship_items)
SOL = [0, 24, 194, 9999]
TAILC = ship(TAIL, ship=(110, 200))
TSIDE = dict(TAIL, planets=[dict(TP, tail=0.0)])
OBJ = [('sprite_giant_refuel', SPRL, 0, SOL, ()), ('sprite_giant_linger', LING, 0, None, ()),
       ('sprite_giant_ability_off', off(SPRL), 0, SOL, ()),
       ('flare_hit', RING, 0, None, ()), ('flare_after', RING, 120, None, ()), ('flare_shield', RING, 0, None, ('shield',)),
       ('flare_ability_off', off(RING), 0, None, ()),
       ('magtail_catch', TAILC, 0, None, ()), ('magtail_ability_off', off(TAILC), 0, None, ()), ('magtail_side', TSIDE, 0, None, ())]


def eng(c, f):
    return 7200 if c == 0 else (f if c == 1 else (f - 1 if c in (4, 8, 10, 11, 14, 18, 19, 20) else f + 1))


def one(sim, lay, L, th, items=()):
    th = th or [0, 0, 0, 0]
    o = sim.run(lay, [th[0]], [th[1]], L=L, A2=[th[2]], B2=[th[3]], maxf=7300, ship_items=items)
    c = int(o['res'][0]); f = int(o['fr'][0])
    return CODE.get(c, c), eng(c, f), int(o['sprite_f'][0]), int(o['mag_f'][0]), int(o['mgr_f'][0])


def show(sim, rows):
    for nm, lay, L, th, items in rows:
        r = one(sim, lay, L, th, items)
        print(nm, r[0], 'engine', r[1], 'sprf', r[2], 'magf', r[3], 'mgrf', r[4])


def eq(seed=0, cnt=20):
    import t106, t110a, t110b, t118a, t136a, t136b, t141a, t141b, t80, t145a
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
    for nm, lay, L, _h, it in t145a.OBJ:
        todo.append((nm, lay, L, dict(ship_items=it)))
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            bad = t106.same(sim38.run(lay, A, B, **kw), sim39.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES + t110b.CASES + t118a.CASES:
        for Ls in range(max(0, L - 30), L + 31, 6):
            bad = t106.same(t118a.one(lay, Ls, hold, kw, sim38), t118a.one(lay, Ls, hold, kw, sim39)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'obj': show(sim39, OBJ)
    elif a[0] == 'orig': show(sim38, [(nm, orig(lay), L, h, it) for nm, lay, L, h, it in OBJ])
