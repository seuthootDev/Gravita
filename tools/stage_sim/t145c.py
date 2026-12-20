# T145c 강화판 G(sim40).  사용: python t145c.py eq [seed] [수] | obj | scan
#  eq:  불안정 웜홀 없는 배치(t145b eq 표 + T145b OBJ 배치 + 원본 웜홀 배치)에서 sim40 == sim39(비트까지).
#  obj: 테스트 씬 T145c_Unstable 기대값(= ReplayRunner OBJ 줄). 중력원 없음, 직선: 출발 → 입구 → A(위) = Goal / B(아래) = 맵 밖.
#  엔진 OBJ 프레임 = 아래 engine − 1(다섯 줄 모두, 경계 L 44·45는 시뮬과 같음 — ReplayRunner 주석).
#  scan: 출발 L마다 결과(경계 L 찾기).  프레임 규약(t145b): Goal WIN fr · MAP_OUT fr − 1.
#  강화 테서랙트는 칠만 달라 시뮬 바뀜 없음(엔진 T126a_Tess props 줄 = 원본 줄).
import sys, numpy as np
import sim39, sim40
CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET_COLLISION', 4: 'MAP_OUT'}
IN = dict(p=(400, 324), partner=1, off=(48, 0), alt=2, off_b=(48, 0), per=240, open=120, ph=0)
UN = dict(ship=(110, 324), v0=(200, 0), fuel=1.0, G=(980, 150), planets=[],
          worm=[IN, dict(p=(700, 150), partner=-1, exit=True), dict(p=(700, 500), partner=-1, exit=True)])


def off(lay):
    return dict(lay, worm=[dict(lay['worm'][0], item='ability_off')] + lay['worm'][1:])


def eng(c, f):
    return 7200 if c == 0 else (f if c == 1 else (f - 1 if c in (4,) else f + 1))


def one(sim, lay, L):
    o = sim.run(lay, [0], [0], L=L, maxf=7300)
    c = int(o['res'][0]); f = int(o['fr'][0])
    return CODE.get(c, c), eng(c, f), int(o['warped'][0])


OBJ = [('unstable_a', UN, 0), ('unstable_b', UN, 60), ('unstable_ability_off', off(UN), 60),
       ('unstable_edge_a', UN, 44), ('unstable_edge_b', UN, 45)]


def show(rows):
    for nm, lay, L in rows:
        r = one(sim40, lay, L)
        print(nm, 'L', L, r[0], 'engine', r[1], 'warped', r[2])


def scan():
    for L in range(30, 70):
        print(L, one(sim40, UN, L))


def eq(seed=0, cnt=20):
    import t106, t145b, t145a, t110a, t110b, t118a
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    for nm, lay, L, _h, it in t145b.OBJ + t145a.OBJ:
        todo.append((nm, lay, L, dict(ship_items=it)))
    # 원본 웜홀(양방향 짝) — 불안정 키 없음
    todo.append(('worm_plain', dict(UN, worm=[dict(p=(400, 324), partner=1, off=(48, 0)), dict(p=(700, 150), partner=0, off=(48, 0))]), 0, {}))
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            bad = t106.same(sim39.run(lay, A, B, **kw), sim40.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES + t110b.CASES + t118a.CASES:
        for Ls in range(max(0, L - 30), L + 31, 6):
            bad = t106.same(t118a.one(lay, Ls, hold, kw, sim39), t118a.one(lay, Ls, hold, kw, sim40)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'obj': show(OBJ)
    elif a[0] == 'scan': scan()
