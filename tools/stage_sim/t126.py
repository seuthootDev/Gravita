# T126b 테서랙트 시뮬(sim32).  사용: python t126.py [eq [seed 수] | obj | wrong]
#  eq   : 테서랙트가 없는 배치(t106 cases + kitchen + T110a·T110b·T118a·T118b 표)에서 sim32 == sim31(출력 전 키, trace 포함 비트까지).
#  obj  : 테스트 씬 scenes/tests/objects/T126a_Tess.tscn을 sim32로 — ReplayRunner OBJ 7줄(tess_*)과 결과·프레임·포인트, 코어 frame 254.
#  wrong: 틀린 포인트 격자(wrong_grid) — 테스트 씬 P1·P2 본 맵 2 WIN 0, P0(답) > 0.
# 스테이지(T127~)는 main1(lay)·main2(lay, k)를 그 스테이지 배치로 만들고 wrong_grid를 그대로 쓴다.
import sys, numpy as np
import sim31, sim32
import t110a

CODE = {**t110a.CODE, 16: 'POINT', 17: 'CORE'}
ef = t110a.engine_frames
MAXF = 7200

# ── 테스트 씬 T126a_Tess (씬 값 그대로) ──
ROOM_P = (4000, 0)
ROOM_PLANETS = [dict(p=(4600, 160), cls=1)]            # Room/RoomPlanet (Planet_Ice M = 얼음 그림뿐, 능력 없음)
POINTS = [(5000, 60), (4265, 78), (4772, 30)]                     # P0 반사판(답) · P1 행성 S · P2 바람 띠
ELEMENTS = [                                                      # 포인트 k → 본 맵 2에 들어가는 오렌지 요소(원본 물리)
    dict(refl=[dict(p=(560, 324), ang=-0.785398, len=120.0)]),
    dict(planets=[dict(p=(760, 240), cls=0)]),
    dict(wind=[dict(p=(560, 324), size=(160, 90), ang=90.0)]),
]
BASE = dict(ship=(150, 324), v0=(80, 0), wb=(0, 0, 1152, 648))
MAIN1 = dict(BASE, fuel=3.0, planets=list(ROOM_PLANETS),
             tess=dict(hole=[(700, 324)], room=dict(p=ROOM_P, size=(1152, 648), entry=(120, 324), vel=(150, 0)), points=POINTS))
ANSWER = 0
MAIN2_SOL = (0, 60)   # solution_thrust, launch_frame 0


def main2(k, base=None):
    """본 맵 2 배치: 주황 블랙홀 닫힘(없음) + 포인트 k 요소. 방 천체는 먼 좌표라 넣어도 같다(엔진 그대로 둠)."""
    lay = dict(base or dict(BASE, fuel=2.0, G=(560, 130), planets=list(ROOM_PLANETS)))
    for key, v in ELEMENTS[k].items():
        lay[key] = list(lay.get(key, [])) + list(v)
    return lay


# ReplayRunner OBJ 7줄(T126a 엔진 기대값): 이름, 본 맵 1 추진(None = 없음), force_point, 기대 결과, 엔진 frames, 포인트
OBJ = [
    ('tess_answer', (255, 345), None, 'WIN', 179, 0),
    ('tess_short_p1', (254, 264), None, 'MAP_OUT', 313, 1),
    ('tess_mid_p2', (254, 299), None, 'MAP_OUT', 350, 2),
    ('tess_force_p0', None, 0, 'WIN', 179, 0),
    ('tess_force_p1', None, 1, 'MAP_OUT', 313, 1),
    ('tess_force_p2', None, 2, 'MAP_OUT', 350, 2),
    ('tess_room_idle', (0, 0), None, 'TIMEOUT', 7200, -1),
]
CORE_F = 254  # 엔진: 출발 0, 본 맵 1 추진 없음 → 코어 frame 254


def obj():
    ok = True
    o = sim32.run(dict(MAIN1, tess=dict(MAIN1['tess'], room=None)), [0], [0], L=0, maxf=MAXF)
    c = int(o['res'][0]); good = CODE.get(c) == 'CORE' and int(o['core_f'][0]) == CORE_F
    ok &= good
    print('core_only', CODE.get(c, c), 'core_f', int(o['core_f'][0]), 'engine', CORE_F, 'OK' if good else 'MISMATCH')
    for name, th, fp, exp, efr, ept in OBJ:
        if fp is None:
            A, B = th
            o1 = sim32.run(MAIN1, [A], [B], L=0, maxf=MAXF)
            c1 = int(o1['res'][0]); k = int(o1['pt'][0])
            info = 'core_f %d pt_f %d' % (int(o1['core_f'][0]), int(o1['pt_f'][0]))
            if c1 != 16:
                c, f = c1, ef(c1, int(o1['fr'][0]))
                good = CODE.get(c) == exp and f == efr and k == ept and int(o1['core_f'][0]) == CORE_F
                ok &= good
                print(name, 'main1', CODE.get(c, c), 'frames', f, 'pt', k, info, '| engine', exp, efr, ept, 'OK' if good else 'MISMATCH')
                continue
        else:
            k = fp; info = 'force_point'
        o2 = sim32.run(main2(k), [MAIN2_SOL[0]], [MAIN2_SOL[1]], L=0, maxf=MAXF)
        c = int(o2['res'][0]); f = ef(c, int(o2['fr'][0]))
        good = CODE.get(c) == exp and f == efr and k == ept
        ok &= good
        print(name, CODE.get(c, c), 'frames', f, 'pt', k, info, '| engine', exp, efr, ept, 'OK' if good else 'MISMATCH')
    print('obj', 'ALL OK' if ok else 'MISMATCH')
    return ok


def wrong_grid(lay2, Ls, As, Ns, items=(('none', None, {}),), maxf=1800, mod=sim32):
    """틀린 포인트 격자: 본 맵 2 배치 lay2에서 L × A(출발 뒤 몇 프레임에 밀기 시작) × N(밀기 길이) × 아이템 설정마다 WIN 수.
    items = [(이름, lay 바꾸는 함수 또는 None, run 인자 dict)] — 저장 아이템 지름길 설정(예: 행성 gravity_off, ship_items)을 넣는다.
    반환 {이름: WIN 수}. 한 번 밀기(A..A+N, 연료 안). 틀린 포인트는 모든 설정 0이어야 한다."""
    out = {}
    for nm, fn, kw in items:
        lay = fn(lay2) if fn else lay2
        win = 0
        for L in Ls:
            A = np.array([L + a for a in As for _ in Ns]); B = np.array([L + a + n for a in As for n in Ns])
            A = np.concatenate([[0], A]); B = np.concatenate([[0], B])   # 첫 원소 = 방치
            o = mod.run(lay, A, B, L=L, maxf=maxf, **kw)
            win += int((o['res'] == 1).sum())
        out[nm] = win
    return out


def item_sets(lay2):
    """테스트 씬용 아이템 설정: 없음 · 우주선 아이템 둘 · 본 맵 2 천체마다 중력 셋."""
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    for i, p in enumerate(lay2.get('planets', [])):
        if p['p'][0] > 1152: continue  # 방 천체
        for it in ('gravity_up', 'gravity_down', 'gravity_off'):
            def fn(l, i=i, it=it):
                ps = [dict(q) for q in l['planets']]; ps[i]['item'] = it; return dict(l, planets=ps)
            s.append(('p%d_%s' % (i, it), fn, {}))
    return s


def wrong():
    Ls = range(0, 60, 3); As = range(0, 240, 3); Ns = range(2, 121, 3)
    ok = True
    for k in range(3):
        lay2 = main2(k)
        r = wrong_grid(lay2, Ls, As, Ns, item_sets(lay2))
        tot = sum(r.values()); exp0 = k != ANSWER
        good = (tot == 0) if exp0 else (r['none'] > 0)
        ok &= good
        print('P%d' % k, 'answer' if k == ANSWER else 'wrong', r, 'OK' if good else 'FAIL')
    print('wrong', 'ALL OK' if ok else 'FAIL', 'grid', len(Ls), 'x', len(As), 'x', len(Ns))
    return ok


def eq(seed=0, cnt=40):
    import t106, t110b, t118a, t118b
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            bad = t106.same(sim31.run(lay, A, B, **kw), sim32.run(lay, A, B, **kw)); tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES + t110b.CASES + t118a.CASES:
        for Ls in range(max(0, L - 30), L + 31, 3):
            bad = t106.same(t118a.one(lay, Ls, hold, kw, sim31), t118a.one(lay, Ls, hold, kw, sim32)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    for name, lay, L, hold, kw in t118b.CASES:
        for Ls in range(max(0, L - 30), L + 31, 3):
            bad = t106.same(t118b.one(lay, Ls, hold, kw, sim31), t118b.one(lay, Ls, hold, kw, sim32)); tot += 1
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    n_c = len(todo) + len(t110a.CASES) + len(t110b.CASES) + len(t118a.CASES) + len(t118b.CASES)
    print('cases', n_c, 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'wrong': wrong()
    else: obj()
