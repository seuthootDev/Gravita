# T141b 강화판 D(sim37).  사용: python t141b.py eq [seed 수] | obj | orig
#  eq:  강화판 D 없는 배치(t141a eq와 같은 표 + T141a 강화판 C 배치)에서 sim37 == sim36(비트까지).
#  obj: 테스트 씬 기대값(= ReplayRunner OBJ 줄). T141b_FrbRep(T76a 배치, 반복 FRB) · T141b_Carrington(T65 배치, 캐링턴) ·
#       T141b_Hurricane(허리케인, 고정 r 40). orig = 같은 배치 원본(sim36).
#  프레임 규약(t58): 엔진 frames = Goal WIN fr · MAP_OUT/HEAT/CORONA/COMET/DISK fr − 1 · 몸 충돌 fr + 1 · TIMEOUT 7200.
import sys, numpy as np
import sim36, sim37
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT', 9: 'STORM'}
FRB = dict(p=(576, 324), cls=1, ab='frb', phase=0.0, strong=True)
FRL = dict(ship=(110, 100), v0=(200, 0), fuel=1.0, G=(1005, 197), planets=[FRB])
GEO = dict(p=(420, 324), r=100.0, flip=3.0, phase=0.0, strong=True)
GEL = dict(ship=(110, 324), v0=(210, 0), fuel=1.0, G=(513, 480), planets=[], geo=[GEO])
HUR = dict(p=(576, 324), r=40.0, strong=True)
HUL = dict(ship=(110, 390), v0=(200, 0), fuel=1.0, G=(1000, 324), storm=[HUR])


def off(lay, key):  # 능력 무효 아이템을 강화판에 건 배치
    return dict(lay, **{key: [dict(o, item='ability_off') for o in lay[key]]})


def orig(lay, key):  # 같은 배치 원본
    return dict(lay, **{key: [{k: v for k, v in o.items() if k != 'strong'} for o in lay[key]]})


# (이름, 배치, L(출발 프레임), 추진 [A, B]) — 엔진 OBJ 줄 이름과 같다
RING = dict(HUL, ship=(110, 290))
OBJ = [('frb_rep_push', FRL, 60, [0, 0]), ('frb_rep_second', FRL, 140, [0, 0]), ('frb_rep_ability_off', off(FRL, 'planets'), 140, [0, 0]),
       ('carrington_flip', GEL, 0, [0, 0]), ('carrington_window', GEL, 110, [0, 0]), ('carrington_ability_off', off(GEL, 'geo'), 0, [0, 0]),
       ('hurricane_hit', HUL, 0, [0, 0]), ('hurricane_ring', RING, 0, [0, 0]), ('hurricane_cw', dict(HUL, storm=[dict(HUR, spin=1)]), 0, [0, 0]),
       ('hurricane_ability_off', off(HUL, 'storm'), 0, [0, 0])]


def eng(c, f):
    return 7200 if c == 0 else (f if c == 1 else (f - 1 if c in (4, 8, 10, 18, 19) else f + 1))


def one(sim, lay, L, AB=(0, 0)):
    o = sim.run(lay, [max(AB[0], L)], [max(AB[1], L)], L=L, maxf=7300)
    c = int(o['res'][0]); f = int(o['fr'][0])
    return CODE.get(c, c), eng(c, f), int(o['frb_n'][0]), int(o['geo_f'][0]), int(o['mag_f'][0])


def show(sim, rows):
    for nm, lay, L, AB in rows:
        r = one(sim, lay, L, AB)
        print(nm, r[0], 'engine', r[1], 'pushes', r[2], 'geo', r[3], 'mag', r[4])


def eq(seed=0, cnt=20):
    import t106, t110a, t110b, t118a, t136a, t136b, t141a
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    import t127a_lay, t127b_lay, t127c_lay, t127d_lay
    for m in (t127a_lay, t127b_lay, t127c_lay, t127d_lay):
        todo.append((m.__name__ + '1', m.main1(), 0, {}))
    for nm, lay, _AB in t136a.OBJ:
        todo.append((nm, lay, 0, {}))
    for nm, lay, L, _AB, kw in t136b.OBJ:
        todo.append((nm, lay, L, kw))
    for nm, lay, L, _AB in t141a.OBJ:
        todo.append((nm, lay, L, {}))
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            bad = t106.same(sim36.run(lay, A, B, **kw), sim37.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES + t110b.CASES + t118a.CASES:
        for Ls in range(max(0, L - 30), L + 31, 6):
            bad = t106.same(t118a.one(lay, Ls, hold, kw, sim36), t118a.one(lay, Ls, hold, kw, sim37)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'obj': show(sim37, OBJ)
    elif a[0] == 'orig':
        def o_(lay):
            for k in ('planets', 'geo', 'storm'):
                if lay.get(k): lay = orig(lay, k)
            return lay
        show(sim36, [(nm, o_(lay), L, AB) for nm, lay, L, AB in OBJ])
