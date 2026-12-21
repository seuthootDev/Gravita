# T151b 강화판 I(sim42).  사용: python t151b.py eq [seed] [수] | obj | orig | scan | path
#  eq:  강화판 I 없는 배치(t151a eq 표 + 강화판 H + T118b 설치탄 표)에서 sim42 == sim41(비트까지).
#  obj: 테스트 씬 T151b_* 기대값(= ReplayRunner OBJ 줄). Burst = T110a 봉인탄 배치(사거리 끝이 길에서 60px), Mag·Wind·Storm = T118b 설치탄 배치.
#  orig = 같은 배치 원본(sim41).  scan = 출발 L마다 결과.  프레임 규약 = t110a.engine_frames. 아인슈타인 링은 보기만이라 시뮬에 없음.
import sys, numpy as np
import sim41, sim42, t110a, t118b, t151a

CODE = dict(t110a.CODE); CODE.update({0: 'TIMEOUT', 1: 'WIN', 4: 'MAP_OUT'})
BT = dict(t110a.ST, reach=160.0, strong=True)
BURST = dict(t110a.SHELL, turret=[BT])
DIRECT = dict(t110a.SHELL, turret=[dict(BT, reach=400.0)])


def dep(lay, G=None, **kw):
    t = lay['turret'][0]
    return dict(lay, turret=[dict(t, strong=True, dep=dict(t['dep'], **kw))], **({'G': G} if G else {}))


MAG = dep(t118b.MAG, (638, 613), tail=60.0)
WIND = dep(t118b.WIND, (994, 163))
STORM = dep(t118b.STORM)
RIDE = dict(STORM, ship=(150, 320))  # 고리(반경 88)만 스침
off, orig = t151a.off, t151a.orig
SH = ('shield',); H = 400
OBJ = [('burst_hit', BURST, 0, H, ()), ('burst_late', BURST, 60, H, ()), ('burst_shield', BURST, 0, H, SH), ('burst_ability_off', off(BURST), 0, H, ()),
       ('burst_direct', DIRECT, 0, H, ()), ('burst_direct_off', off(DIRECT), 0, H, ()),
       ('depS_mag_on', MAG, 0, None, ()), ('depS_mag_late', MAG, 300, None, ()), ('depS_mag_ability_off', off(MAG), 0, None, ()),
       ('depS_wind_on', WIND, 0, None, ()), ('depS_wind_late', WIND, 300, None, ()), ('depS_wind_ability_off', off(WIND), 0, None, ()),
       ('depS_storm_on', STORM, 0, None, ()), ('depS_storm_late', STORM, 300, None, ()), ('depS_storm_ability_off', off(STORM), 0, None, ()),
       ('depS_storm_shield', STORM, 0, None, SH), ('depS_storm_ring', RIDE, 0, None, ()), ('depS_storm_ring_off', off(RIDE), 0, None, ()),
       ('depS_mag_ends_inside', MAG, 210, None, ())]


def one(sim, lay, L, hold, items=(), **kw):
    o = sim.run(lay, [L if hold else 0], [L + hold if hold else 0], L=L, maxf=7300, ship_items=items, **kw)
    c = int(o['res'][0]); f = int(o['fr'][0])
    return o, '%s engine %d ' % (CODE.get(c, c), t110a.engine_frames(c, f)) + ' '.join('%s %d' % (k, int(o[k][0])) for k in ('seal_n', 'lock_f', 'geo_f', 'wind_f', 'shield_f') if k in o)


def show(sim, tr=lambda q: q):
    for nm, lay, L, h, it in OBJ:
        print(nm, 'L', L, one(sim, tr(lay), L, h, it)[1])


def scan():
    for nm, lay, h in [('burst', BURST, H), ('direct', DIRECT, H), ('mag', MAG, None), ('wind', WIND, None), ('storm', STORM, None)]:
        for L in range(0, 481, 30):
            print(nm, L, one(sim42, lay, L, h)[1])


def path():
    for nm, lay, L in [('mag', MAG, 0), ('wind', WIND, 0), ('storm', STORM, 0), ('storm', STORM, 300)]:
        o, s = one(sim42, {k: v for k, v in lay.items() if k != 'G'}, L, None, SH, trace=True)
        t = np.asarray(o['tr']); print(nm, L, s, t.shape); t = t.reshape(-1, 5)[:, :2]
        print([tuple(int(v) for v in p) for p in t[100::10] if np.isfinite(p).all()])


def eq(seed=0, cnt=20):
    import t106, t145a, t145b, t145c, t136a, t136b, t141a, t141b, t110b, t118a
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    todo += [(nm, lay, L, dict(ship_items=it)) for nm, lay, L, _h, it in t145b.OBJ + t145a.OBJ]
    todo += [(nm, lay, 0, {}) for nm, lay, _AB in t136a.OBJ] + [(nm, lay, L, kw) for nm, lay, L, _AB, kw in t136b.OBJ]
    todo += [(nm, lay, L, {}) for nm, lay, L, _AB in t141a.OBJ + t141b.OBJ] + [(nm, lay, L, {}) for nm, lay, L in t145c.OBJ]
    todo += [(nm, lay, L, dict(ship_items=it)) for nm, lay, L, it in t151a.OBJ]
    tab = t110a.CASES + t110b.CASES + t118a.CASES + t118b.CASES
    todo += [(nm, lay, L, kw) for nm, lay, L, _h, kw in tab]
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            bad = t106.same(sim41.run(lay, A, B, **kw), sim42.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in tab:
        for Ls in range(max(0, L - 30), L + 31, 6):
            bad = t106.same(t118a.one(lay, Ls, hold, kw, sim41), t118a.one(lay, Ls, hold, kw, sim42)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'obj': show(sim42)
    elif a[0] == 'orig': show(sim41, orig)
    elif a[0] == 'scan': scan()
    elif a[0] == 'path': path()
