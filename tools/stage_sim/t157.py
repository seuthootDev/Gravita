# T157 이중 테서랙트 시뮬(sim43).  사용: python t157.py [obj | eq | scan]
#  obj : 테스트 씬 scenes/tests/objects/T157_Tess2.tscn을 sim43으로 — 층마다 결과·포인트·프레임 + 9조합 MAIN3(force_point).
#  eq  : sim43.run == sim42.run(같은 커널, t106 cases 몇 개로 확인).
import sys, numpy as np
import sim42, sim43, t110a

CODE = {**t110a.CODE, 16: 'POINT', 17: 'CORE'}
ef = t110a.engine_frames
MAXF = 7200
RA = (4000, 0); RB = (4000, 2000)
ROOM_LOCAL = [(1000, 60), (265, 78), (772, 30)]            # T126a 방 자리(밀기 90 · 10 · 45f)
D = dict(
    base=dict(ship=(150, 324), v0=(80, 0), wb=(0, 0, 1152, 648), G=(960, 193),
              planets=[dict(p=(RA[0] + 600, RA[1] + 160), cls=1), dict(p=(RB[0] + 600, RB[1] + 160), cls=1)]),
    holeA=(700, 324), roomA=dict(p=RA, size=(1152, 648), entry=(120, 324), vel=(150, 0)),
    pointsA=[(RA[0] + x, RA[1] + y) for x, y in ROOM_LOCAL],          # a0 반사판(답) · a1 행성 S · a2 바람 띠
    elemsA=[dict(refl=[dict(p=(560, 324), ang=-0.785398, len=120.0)]),
            dict(planets=[dict(p=(760, 240), cls=0)]),
            dict(wind=[dict(p=(560, 324), size=(160, 90), ang=90.0)])],
    holeB=(560, 70), roomB=dict(p=RB, size=(1152, 648), entry=(120, 324), vel=(150, 0)),
    # 방 B는 같은 방이지만 번호를 돌림: (265,78) = b0, (772,30) = b1, (1000,60) = b2 → 밀기 90f = b2
    pointsB=[(RB[0] + 265, RB[1] + 78), (RB[0] + 772, RB[1] + 30), (RB[0] + 1000, RB[1] + 60)],
    elemsB=[dict(planets=[dict(p=(400, 520), cls=0)]),
            dict(wind=[dict(p=(860, 480), size=(160, 90), ang=0.0)]),
            dict(refl=[dict(p=(560, 170), ang=-0.785398, len=120.0)])],
    fuel1=3.0, fuel2=3.0, fuel3=2.0)
ANSWER = (0, 2)
MAIN3_SOL = (0, [0], [60])


def show(name, D_, s1, s2):
    r = sim43.run_double(D_, s1, s2, MAIN3_SOL, maxf=MAXF)
    print(name, [(ly, CODE.get(c, c), f, pt, cf) for ly, c, f, pt, cf in r], 'last engine frames', ef(r[-1][1], r[-1][2]))
    return r


def obj():
    core = sim43.run(sim43.main1(D), [0], [0], L=0, maxf=MAXF)
    c1 = int(core['core_f'][0]); print('main1 idle core_f', c1)
    m2 = sim43.run(sim43.main2(D, 0), [0], [0], L=0, maxf=MAXF)
    c2 = int(m2['core_f'][0]); print('main2(a0) idle core_f', c2, CODE.get(int(m2['res'][0])), 'pt', int(m2['pt'][0]))
    for nm, n1, n2 in [('answer', 90, 90), ('a1_b2', 10, 90), ('a0_b0', 90, 10), ('a0_b1', 90, 45)]:
        show(nm, D, (0, [c1 + 1], [c1 + 1 + n1]), (0, [c2 + 1], [c2 + 1 + n2]))
    for a in range(3):
        for b in range(3):
            o = sim43.run(sim43.main3(D, a, b), MAIN3_SOL[1], MAIN3_SOL[2], L=MAIN3_SOL[0], maxf=MAXF)
            c = int(o['res'][0])
            print('force', a * 3 + b, 'a%d b%d' % (a, b), CODE.get(c, c), 'engine frames', ef(c, int(o['fr'][0])), '<- answer' if (a, b) == ANSWER else '')


def eq():
    import t106
    rng = np.random.default_rng(0); fails = tot = 0
    for nm, lay, L0, kw0 in t106.cases(rng)[:20]:
        A, B, kw = t106.rnd_args(rng, 100, lay); kw['L'] = L0; kw.update(kw0)
        bad = t106.same(sim42.run(lay, A, B, **kw), sim43.run(lay, A, B, **kw)); tot += 100
        if bad: fails += 1; print('DIFF', nm, bad)
    for lay in (sim43.main1(D), sim43.main2(D, 0), sim43.main3(D, 0, 2)):
        A = np.arange(0, 300, 3); B = A + 40
        bad = t106.same(sim42.run(lay, A, B, maxf=2000), sim43.run(lay, A, B, maxf=2000)); tot += len(A)
        if bad: fails += 1; print('DIFF double', bad)
    print('runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    eq() if a[0] == 'eq' else obj()
