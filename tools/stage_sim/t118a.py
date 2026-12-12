# T118a 구조 캡슐 + 중력건 + 구조 보상(sim30).  사용: python t118a.py [eq [seed 수] | obj | scan]
#  eq : 새 것이 없는 배치(t106 cases + kitchen + T110a·T110b 테스트 표)에서 sim30 == sim29(출력 전 키, trace 포함 비트까지) + tow_f −1·resc·gun_f 0.
#  obj: 테스트 씬(scenes/tests/objects/T118a_*.tscn, ally = T110a_Laser·T110a_Shell·T110b_Freeze 씬에 ally_help) 시뮬 결과.
#   엔진 ReplayRunner OBJ 줄과 결과·프레임·towf·rescued·gunf(·locked·frozen)가 같아야 한다. 프레임 비교는 t110a.engine_frames.
import sys, numpy as np
import sim29, sim30
import t110a, t110b

CODE = t110a.CODE
ef = t110a.engine_frames

# 구조: 우주선 (150,324) → 오른쪽 120, 연료 2초 꾹. 캡슐 (500,300)에서 아래로 12 px/s, 60px 가면 잃음(프레임 300).
#  출발 0 = 프레임 91에 잡아 끌고(추진 ×0.75) Goal / 120 = 늦게 잡음 / 200 = 캡슐이 이미 아래로 지나감 / drift_len 10 = 프레임 50에 잃음.
RC = dict(p=(500, 300), ang=90.0, len=60.0)
RES = dict(ship=(150, 324), v0=(120, 0), fuel=2.0, G=(1050, 324), rescue=[RC])
# 중력건: 우주선 (150,165) → 오른쪽 240(추진 없음), 행성 M (576,400). 건 (576,640) 위로 reach 190(행성 아래 표면), period 480, 강화.
#  출발 0 = 강화 창(나이 70~249) 안에 지나 더 휘어 Goal (901,480) / 능력 무효·약화·출발 240(창 밖) = 덜 휘어 맵 밖.
GT = dict(p=(576, 640), kind='gun', aim=-90.0, reach=190.0, period=480, target=0, up=True)
GUN = dict(ship=(150, 165), v0=(240, 0), fuel=1.0, planets=[dict(p=(576, 400), cls=1)], G=(901, 480), turret=[GT])
HOLD = 400
CASES = [  # 이름, 배치, L, 추진 길이(None = 없음), 그 밖
    ('rescue_pick', RES, 0, HOLD, {}),
    ('rescue_late_pick', RES, 120, HOLD, {}),
    ('rescue_miss', RES, 200, HOLD, {}),
    ('rescue_lost', dict(RES, rescue=[dict(RC, len=10.0)]), 0, HOLD, {}),
    ('gun_up_bend', GUN, 0, None, {}),
    ('gun_ability_off', dict(GUN, turret=[dict(GT, item='ability_off')]), 0, None, {}),
    ('gun_down', dict(GUN, turret=[dict(GT, up=False)]), 0, None, {}),
    ('gun_window_missed', GUN, 240, None, {}),
    ('gun_item_down', dict(GUN, planets=[dict(p=(576, 400), cls=1, item='gravity_down')]), 0, None, {}),
    # 구조 보상(ally): T110a 레이저 출발 480 = 발사 번호 2(셋째 발) — 끔이면 LASER, 켬이면 막혀 통과. 봉인 30·빙결 15.
    ('ally_laser_third_off', t110a.LASER, 480, None, {}),
    ('ally_laser_third', t110a.LASER, 480, None, dict(ally=True)),
    ('ally_laser_first', t110a.LASER, 0, None, dict(ally=True)),
    ('ally_shell_half', t110a.SHELL, 0, HOLD, dict(ally=True)),
    ('ally_freeze_half', dict(t110b.FREEZE), t110b.LF, None, dict(ally=True)),
]


def one(lay, L, hold, kw, mod=sim30):
    A, B = (L, L + hold) if hold else (0, 0)
    return mod.run(lay, [A], [B], L=L, maxf=7300, **kw)


def obj():
    for name, lay, L, hold, kw in CASES:
        o = one(lay, L, hold, kw)
        c = int(o['res'][0]); f = int(o['fr'][0])
        print(name, CODE.get(c, c), 'sim_fr', f, 'engine', ef(c, f), 'towf', int(o['tow_f'][0]), 'rescued', bool(o['resc'][0]),
              'gunf', int(o['gun_f'][0]), 'locked', int(o['lock_f'][0]), 'frozen', int(o['frz_f'][0]), 'fuel', round(float(o['fuel'][0]), 3))


def scan():
    for nm, lay, hold in [('rescue', RES, HOLD), ('gun', GUN, None), ('gun_down', dict(GUN, turret=[dict(GT, up=False)]), None)]:
        row = []
        for L in range(0, 481, 20):
            o = one(lay, L, hold, {})
            row.append('%d:%s/%d/%d/%d' % (L, CODE.get(int(o['res'][0])), int(o['fr'][0]) - L, int(o['tow_f'][0]), int(o['gun_f'][0])))
        print(nm, ' '.join(row))


NEW = ('tow_f', 'resc', 'gun_f')


def _pop(o):
    t, r, g = o.pop('tow_f'), o.pop('resc'), o.pop('gun_f')
    return [k for k, bad in (('tow_f', (t != -1).any()), ('resc', r.any()), ('gun_f', g.any())) if bad]


def eq(seed=0, cnt=40):
    import t106
    rng = np.random.default_rng(seed); fails = tot = 0
    todo = t106.cases(rng) + [('kitchen%d' % i, t106.kitchen(rng), 0, {}) for i in range(cnt)]
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = t106.rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            o = sim30.run(lay, A, B, **kw); extra = _pop(o)
            bad = t106.same(sim29.run(lay, A, B, **kw), o) + extra; tot += n
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    for name, lay, L, hold, kw in t110a.CASES + t110b.CASES:  # 포대 배치(레이저·봉인·빙결·급유)
        for Ls in range(max(0, L - 30), L + 31, 3):
            a, b = one(lay, Ls, hold, kw, sim29), one(lay, Ls, hold, kw, sim30); tot += 1
            extra = _pop(b)
            bad = t106.same(a, b) + extra
            if bad: fails += 1; print('DIFF', name, Ls, bad, flush=True)
    print('cases', len(todo) + len(t110a.CASES) + len(t110b.CASES), 'runs', tot, 'fails', fails)


if __name__ == '__main__':
    a = sys.argv[1:] or ['obj']
    if a[0] == 'eq': eq(*(int(x) for x in a[1:]))
    elif a[0] == 'scan': scan()
    else: obj()
