# T137h Stage 108 배치(씬 값과 같게 유지, sim35). 1600x756, 박자 240f, max_speed 500.
# 본 맵 1 = 출발 → 레이저 1·2(첫 길 비스듬히) → 밀리초 펄서 곁 밀기(켜짐 수) → 태양풍 폭풍 띠 → 주황 블랙홀.
# 방 = 행성 S + 달 둘(M 주기 2초 · L 주기 4초). 본 맵 2 = 오렌지 웜홀 짝(답 ◆, 입구는 펄서 뒤 본 맵 1 길 위) → 가속 반사판 → 레이저 3·4 사이 Goal.
# 탐색: t137h_g1 → t137h_loc1(본 맵 1, t137h_l3.json) → t137h_g2 → t137h_loc2(본 맵 2, t137h_m2b.json) → t137h_room(seed 1) → t137h_join(달 위상 +76f)
#  → t137h_wr(틀린 요소). 확인 = t137h_x.py
import json, os, copy
_D = os.path.dirname(os.path.abspath(__file__))
SHIP = (90.0, 572.29); V0 = (200.57, 0.0)
WB = (0, 0, 1600, 756); VMAX = 500.0
PULSAR = dict(p=(519.66, 459.28), on=1.0, off=1.0, phase=1.226, strong=True)
LAS = [dict(p=(533.47, 670.07), kind='laser', aim=-127.95, reach=279.7, period=240, phase=1.505),
       dict(p=(352.02, 482.2), kind='laser', aim=118.34, reach=221.2, period=240, phase=2.731),
       dict(p=(1120.17, 511.49), kind='laser', aim=-11.52, reach=232.0, period=240, phase=2.59),
       dict(p=(1202.58, 598.46), kind='laser', aim=-40.68, reach=271.1, period=240, phase=1.598)]
WIND = dict(p=(938.27, 262.54), size=(183.4, 98.0), ang=56.32, strong=True)
OH = (1513.31, 206.64)
REFL = dict(p=(1430.93, 540.21), ang=1.3844, len=140.0, boost=True)
G = (1147.19, 472.95)
WORM = [(734.45, 422.11), (1361.3, 642.47)]          # 답 ◆: 오렌지 웜홀 입구·출구
MAGP = dict(p=(630.8, 515.9), cls=1, ab='mag', spin=1)    # 틀린 ●: 오렌지 자기장 행성 (t137h_wr)
WBELT = dict(p=(657.4, 411.5), size=(186.4, 74.3), ang=-36.5)  # 틀린 ▲: 오렌지 바람 띠(일반 120) (t137h_wr)
AST = [dict(p=(1530.0, 410.0), v=(0.0, 0.0), phase=0.0), dict(p=(1020.0, 448.0), v=(0.0, 0.0), phase=0.0)]   # 정지 소행성 BlockAsteroid1·2: 본 맵 1 Goal 길(오른쪽 끝 돌아오는 호 · 펄서 돌아 오른쪽 직선) 막기, 중력 없음 → tess_goal 0
FUEL = 0.45; TESS_FUEL = 0.53
ROOM_P = (4000.0, 0.0)
_S = 76  # 달 위상 shift(프레임, t137h_join)
ROOM = dict(entry=(178.55, 370.88), vel=(156.97, 30.91), pc=(639.52, 337.38), pcls=0,
            moons=[{'cls': 1, 'R': 114.85, 'w': 3.141592653589793, 'ph': 1.03942 + 3.141592653589793*_S/60},
                   {'cls': 2, 'R': 164.79, 'w': -1.5707963267948966, 'ph': 1.22028 - 1.5707963267948966*_S/60}])
PTS_L = [(708.0, 132.0), (708.0, 540.0), (876.0, 180.0)]    # ● · ▲ · ◆(답) — 방 로컬
ANSWER = 2
STAR = (440.0, 600.0)   # t137h_star2: 별/WIN 0.164


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def base(**kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, vmax=VMAX, fuel=FUEL, margin=160.0, planets=[], pulsar=[dict(PULSAR)],
             turret=[dict(t) for t in LAS], wind=[dict(WIND)], refl=[dict(REFL)], moons=[], ast=[dict(a) for a in AST])
    d.update(kw); return d


def worm():
    return [dict(p=WORM[0], partner=1, off=(0.0, 0.0)), dict(p=WORM[1], partner=0, off=(0.0, 0.0))]


def main2(k=ANSWER, **kw):
    kw.setdefault('G', G); lay = base(**kw)
    if k == 0: lay['planets'] = lay['planets'] + [dict(MAGP)]
    if k == 1: lay['wind'] = lay['wind'] + [dict(WBELT)]
    if k == 2: lay['worm'] = worm()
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

# 해법(엔진 export와 같게): 본 맵 1 = 출발 L, 밀기 [L+A1, L+A1+N1) · 방 밀기 = 코어 frame + ROOM_A부터 ROOM_N. 본 맵 2 = 출발 LAUNCH, 밀기 SOL 절대 frame.
TESS_L = 42; TESS_A = 54; TESS_N = 28; ROOM_A = 20; ROOM_N = 4   # 코어 364 → 방 밀기 [384, 388) (t137h_rob: L 6 · A0 22 · N0 6 · A1 41 · N1 23)
LAUNCH = 166; SOL = (170, 191); STAR_SOL = (198, 221)   # 본 맵 2 띠 L 8 · A 40 · N 13 (t137h_band)
