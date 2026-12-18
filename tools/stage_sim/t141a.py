# T141a 강화판 C(sim36).  사용: python t141a.py eq [seed 수] | obj
#  eq:  강화판 C 없는 배치(t136b eq와 같은 표 + T136b 강화판 B 배치)에서 sim36 == sim35(비트까지).
#  obj: 테스트 씬 기대값(= ReplayRunner OBJ 줄). T141a_Comet(혜성) · T141a_Smbh(초대질량, 상한 600) · T141a_Nebula(암흑 성운, T42_Cloud 배치).
#  프레임 규약(t58): 엔진 frames = Goal WIN fr · MAP_OUT/HEAT/CORONA/COMET/DISK fr − 1 · 몸 충돌 fr + 1 · TIMEOUT 7200.
import sys, numpy as np
import sim35, sim36
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 5: 'BLACK_HOLE', 6: 'HAZARD', 18: 'COMET', 19: 'DISK'}
COM = dict(ship=(110, 324), v0=(210, 0), fuel=1.0, G=(1000, 324), comet=[dict(p=(576, 372), v=(0, -40))])
SMB = dict(ship=(110, 60), v0=(350, 0), fuel=1.0, G=(760, 580), smbh=[dict(p=(576, 324), phase=0.0)], vmax=600.0)
NEB = dict(ship=(110, 324), v0=(210, 0), fuel=2.0, G=(1000, 324), clouds=[dict(p=(576, 324), r=100.0, strong=True, travel=(0, -160), phase=0.0)])


def off(lay, key):  # 능력 무효 아이템을 강화판에 건 배치
    return dict(lay, **{key: [dict(o, item='ability_off') for o in lay[key]]})


# (이름, 배치, L(출발 프레임), 추진 [A, B]) — 엔진 OBJ 줄 이름과 같다
OBJ = [('comet_tail', COM, 0, [0, 0]), ('comet_late', COM, 180, [0, 0]), ('comet_ability_off', off(COM, 'comet'), 0, [0, 0]),
       ('smbh_disk', SMB, 0, [0, 0]), ('smbh_gap', SMB, 48, [0, 0]), ('smbh_ability_off', off(SMB, 'smbh'), 48, [0, 0]),
       ('nebula_hides', NEB, 0, [120, 150]), ('nebula_late', NEB, 120, [120, 150]), ('nebula_ability_off', off(NEB, 'clouds'), 0, [120, 150])]


def eng(c, f):
    return 7200 if c == 0 else (f if c == 1 else (f - 1 if c in (4, 8, 10, 18, 19) else f + 1))


def show(sim, rows):
    for nm, lay, L, AB in rows:
        o = sim.run(lay, [max(AB[0], L)], [max(AB[1], L)], L=L, maxf=7300)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(nm, CODE.get(c, c), 'engine', eng(c, f), 'hidden', int(o['cloud_f'][0]))


def eq(seed=0, cnt=20):
    import t106, t110a, t110b, t118a, t136a, t136b
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    import t127a_lay, t127b_lay, t127c_lay, t127d_lay
    for m in (t127a_lay, t127b_lay, t127c_lay, t127d_lay):
        todo.append((m.__name__ + '1', m.main1(), 0, {}))
    for nm, lay, _AB in t136a.OBJ:
        todo.append((nm, lay, 0, {}))
    for nm, lay, L, _AB, kw in t136b.OBJ:
        todo.append((nm, lay, L, kw))
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            bad = t106.same(sim35.run(lay, A, B, **kw), sim36.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES + t110b.CASES + t118a.CASES:
        for Ls in range(max(0, L - 30), L + 31, 6):
            bad = t106.same(t118a.one(lay, Ls, hold, kw, sim35), t118a.one(lay, Ls, hold, kw, sim36)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'obj': show(sim36, OBJ)
