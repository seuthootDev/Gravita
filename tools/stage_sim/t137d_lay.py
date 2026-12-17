# T137d Stage 104 배치(씬 값과 같게 유지, sim34). 1440x756, 박자 240f.
# 본 맵 1 = 출발 → 용암 M 곁(열 ×2, 밀어야 안 녹음) · 빙결탄(정면) → 자이언트 제트 j1·j2 빔 → 주황 블랙홀.
# 방 = 얼음 행성 S + 달 L 하나(주기 4초). 본 맵 2 = 오렌지 반사판(답 ◆)이 위로 꺾음 → 자이언트 제트 j3·j4 빔 사이 → 액체질소 곁 → Goal.
# 탐색: t137d_g1.py(본 맵 1) → t137d_g3.py(본 맵 2) → t137d_ph2.py(제트 위상) → t128broom.py PER=240 NF=44(방) → t137d_room.py(달 위상 +78f)
#  → t137d_wr.py(틀린 요소). 확인 = t137d_x.py
import math, json
SHIP = (138.5, 423.0); V0 = (214.9, 32.2)
WB = (0, 0, 1440, 756); VMAX = 600.0
LAVA = dict(p=(914.8, 369.5), cls=1, ab='fire', strong=True)
LN2 = dict(p=(358.6, 98.5), cls=0, ab='ice', strong=True)
J1 = dict(p=(1290.6, 238.9), cls=1, ab='giant', dir=170.57, phase=2.305)
J2 = dict(p=(1111.8, 575.8), cls=1, ab='giant', dir=-129.04, phase=1.183)
J3 = dict(p=(558.4, 223.5), cls=0, ab='giant', dir=-158.86, phase=0.0)
J4 = dict(p=(638.6, 82.3), cls=0, ab='giant', dir=-158.86, phase=0.8)
FREEZE = dict(kind='freeze', p=(896.2, 545.4), aim=-168.63, reach=198.0, period=240, phase=2.3)
OH = (1037.5, 282.6)
AST = [dict(p=(1098.0, 198.0), v=(0.0, 0.0), phase=0.0)]   # 정지 소행성 BlockAsteroid: 본 맵 1 Goal 우회 호 막기(INBOX 14:40 후속, _t104g_ast.py)
G = (732.4, 174.4)
REFL = dict(p=(362.2, 456.5), ang=-0.5266, len=120.0)        # 답 ◆: 오렌지 반사판
PLS = dict(p=(388.6, 637.3), cls=0)                              # 틀린 ●: 오렌지 행성 S (t137d_wr.py)
WORM = [(528.0, 481.4), (1309.4, 465.8)]                             # 틀린 ▲: 오렌지 웜홀 입구·출구 (t137d_wr.py)
FUEL = 0.8; TESS_FUEL = 1.0
ROOM_P = (4000.0, 0.0)
ROOM = dict(entry=(111.8, 297.8), vel=(150.8, -11.4), pc=(584.8, 395.5), pcls=0,
            moons=[{'cls': 2, 'R': 145.9, 'w': -1.5707963267948966, 'ph': 4.0317}])
PTS_L = [(780.0, 372.0), (1044.0, 468.0), (972.0, 324.0)]    # ● · ▲ · ◆(답) — 방 로컬
ANSWER = 2
STAR = (760.0, 88.0)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def base(**kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, vmax=VMAX, fuel=FUEL, planets=[dict(LAVA), dict(LN2), dict(J1), dict(J2), dict(J3), dict(J4)],
             turret=[dict(FREEZE)], moons=[], ast=[dict(a) for a in AST])
    d.update(kw); return d


def worm():
    return [dict(p=WORM[0], partner=1, off=(0.0, 0.0)), dict(p=WORM[1], partner=0, off=(0.0, 0.0))]


def main2(k=ANSWER, **kw):
    kw.setdefault('G', G); lay = base(**kw)
    if k == 0: lay['planets'] = lay['planets'] + [dict(PLS)]
    if k == 1: lay['worm'] = worm()
    if k == 2: lay['refl'] = [dict(REFL)]
    return lay


def main1(oh=None, room=True, **kw):
    lay = base(fuel=TESS_FUEL, **kw)
    tess = dict(hole=[oh or OH], room=None, points=[])
    if room:
        lay['planets'] = lay['planets'] + [dict(p=gl(ROOM['pc']), cls=ROOM['pcls'])]
        lay['moons'] = [dict(c=gl(ROOM['pc']), cls=m['cls'], R=m['R'], w=m['w'], ph=m['ph']) for m in ROOM['moons']]
        tess.update(room=dict(p=ROOM_P, size=(1152, 648), entry=ROOM['entry'], vel=ROOM['vel']), points=[gl(p) for p in PTS_L])
    lay['tess'] = tess
    return lay

# 해법(엔진 export와 같게): 본 맵 1 = 출발 L, 밀기 [L+A1, L+A1+N1) · 방 밀기 = 코어 frame + ROOM_A부터 ROOM_N. 본 맵 2 = 절대 frame.
TESS_L = 60; TESS_A = 0; TESS_N = 6; ROOM_A = 0; ROOM_N = 32
LAUNCH = 0; SOL = (54, 85); STAR_SOL = (132, 149)
