# T151a 강화판 H(sim41).  사용: python t151a.py eq [seed] [수] | obj | orig | scan
#  eq:  강화판 H 없는 배치(t145c eq 표 + 불안정 웜홀 + 포대 표)에서 sim41 == sim40(비트까지).
#  obj: 테스트 씬 T151a_* 기대값(= ReplayRunner OBJ 줄). Rapid = T110a 레이저 배치, GunRev = T118a 중력건 배치, Cryo = T110b 빙결 배치 + 용암.
#  orig = 같은 배치 원본(sim40).  scan = 출발 L마다 결과.  프레임 규약 = t110a.engine_frames.
import sys, numpy as np
import sim40, sim41, t110a, t110b, t118a

CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 6: 'HAZARD', 8: 'HEAT', 15: 'LASER'}
RT = dict(t110a.LT, strong=True)
RAPID = dict(t110a.LASER, turret=[RT])
VT = dict(t118a.GT, strong=True)
REV = dict(t118a.GUN, turret=[VT], G=(951, 121))
CT = dict(t110b.FT, strong=True)
CRYO = dict(t110b.FREEZE, turret=[CT])
LAVA = dict(p=(520, 200), cls=0, ab='fire', strong=True)
STEAM = dict(CRYO, planets=[LAVA])


def off(lay):
    return dict(lay, turret=[dict(t, item='ability_off') for t in lay['turret']])


def orig(lay):
    return dict(lay, turret=[{k: v for k, v in t.items() if k != 'strong'} for t in lay['turret']])


SH = ('shield',)
OBJ = [('rapid_gap_pass', RAPID, 0, ()), ('rapid_second', RAPID, 20, ()), ('rapid_third', RAPID, 60, ()), ('rapid_after', RAPID, 90, ()),
       ('rapid_shield', RAPID, 20, SH), ('rapid_ability_off', off(RAPID), 20, ()), ('rapid_off_first', off(RAPID), 0, ()),
       ('gunrev_push', REV, 0, ()), ('gunrev_ability_off', off(REV), 0, ()), ('gunrev_missed', REV, 240, ()),
       ('gunrev_item', dict(REV, planets=[dict(p=(576, 400), cls=1, item='gravity_invert')]), 0, ()),
       ('cryo_hit', CRYO, 30, ()), ('cryo_dodge', CRYO, 0, ()), ('cryo_shield', CRYO, 30, SH), ('cryo_ability_off', off(CRYO), 30, ()),
       ('cryo_steam', STEAM, 30, ())]


def one(sim, lay, L, items=()):
    o = sim.run(lay, [0], [0], L=L, maxf=7300, ship_items=items)
    c = int(o['res'][0]); f = int(o['fr'][0]); g = lambda k: int(o[k][0])
    return '%s engine %d gunf %d freezes %d frozen %d frostf %d steamf %d heat %.3f' % (
        CODE.get(c, c), t110a.engine_frames(c, f), g('gun_f'), g('frz_n'), g('frz_f'), g('frost_f'), g('steam_f'), float(o['peak_heat'][0]))


def show(sim, tr=lambda q: q):
    for nm, lay, L, it in OBJ:
        print(nm, 'L', L, one(sim, tr(lay), L, it))


def scan():
    for nm, lay in [('rapid', RAPID), ('rapid_off', off(RAPID)), ('gunrev', REV), ('cryo', CRYO), ('steam', STEAM)]:
        for L in range(0, 241, 20):
            print(nm, L, one(sim41, lay, L))


def eq(seed=0, cnt=20):
    import t106, t145a, t145b, t145c, t136a, t136b, t141a, t141b
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    todo += [(nm, lay, L, dict(ship_items=it)) for nm, lay, L, _h, it in t145b.OBJ + t145a.OBJ]
    todo += [(nm, lay, 0, {}) for nm, lay, _AB in t136a.OBJ] + [(nm, lay, L, kw) for nm, lay, L, _AB, kw in t136b.OBJ]
    todo += [(nm, lay, L, {}) for nm, lay, L, _AB in t141a.OBJ + t141b.OBJ] + [(nm, lay, L, {}) for nm, lay, L in t145c.OBJ]
    todo += [(nm, lay, L, kw) for nm, lay, L, _h, kw in t110a.CASES + t110b.CASES + t118a.CASES]
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            bad = t106.same(sim40.run(lay, A, B, **kw), sim41.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES + t110b.CASES + t118a.CASES:
        for Ls in range(max(0, L - 30), L + 31, 6):
            bad = t106.same(t118a.one(lay, Ls, hold, kw, sim40), t118a.one(lay, Ls, hold, kw, sim41)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'obj': show(sim41)
    elif a[0] == 'orig': show(sim40, orig)
    elif a[0] == 'scan': scan()
