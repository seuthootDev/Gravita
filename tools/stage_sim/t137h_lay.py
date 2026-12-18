# T137h Stage 108 배치(씬 값과 같게 유지, sim35). 1600x756, 박자 240f, max_speed 500.
# 본 맵 1 = 출발 → 레이저 1·2(첫 길 비스듬히) → 밀리초 펄서 곁 밀기(켜짐 수) → 태양풍 폭풍 띠 → 주황 블랙홀.
# 방 = 행성 S + 달 둘(M 주기 2초 · L 주기 4초). 본 맵 2 = 오렌지 웜홀 짝(답 ◆, 입구는 펄서 뒤 본 맵 1 길 위) → 가속 반사판 → 레이저 3·4 사이 Goal.
# 탐색: t137h_g1 → t137h_loc1(본 맵 1, t137h_l3.json) → t137h_g2 → t137h_loc2(본 맵 2, t137h_m2b.json) → t137h_room(seed 1) → t137h_join(달 위상 +76f)
#  → t137h_wr(틀린 요소). 확인 = t137h_x.py
import json, os, copy
_D = os.path.dirname(os.path.abspath(__file__))
SHIP = (90.0, 572.29); V0 = (191.84, 0.0)
WB = (0, 0, 1600, 756); VMAX = 500.0
PULSAR = dict(p=(513.78, 417.27), on=1.0, off=1.0, phase=0.414, strong=True)
LAS = [dict(p=(533.47, 670.07), kind='laser', aim=-143.83, reach=279.7, period=240, phase=0.418),
       dict(p=(352.02, 482.2), kind='laser', aim=108.3, reach=221.2, period=240, phase=2.731),
       dict(p=(1120.17, 511.49), kind='laser', aim=-9.98, reach=232.0, period=240, phase=2.59),
       dict(p=(1202.58, 598.46), kind='laser', aim=-40.68, reach=271.1, period=240, phase=1.247)]
WIND = dict(p=(878.92, 242.25), size=(183.4, 98.0), ang=31.81, strong=True)
OH = (1513.31, 206.64)
REFL = dict(p=(1434.14, 532.03), ang=1.387, len=140.0, boost=True)
G = (1165.04, 451.47)
WORM = [(734.45, 422.11), (1355.71, 684.79)]          # 답 ◆: 오렌지 웜홀 입구·출구
MAGP = dict(p=(630.8, 515.9), cls=1, ab='mag', spin=1)    # 틀린 ●: 오렌지 자기장 행성 (t137h_wr)
WBELT = dict(p=(623.7, 340.3), size=(171.8, 92.0), ang=-88.1)  # 틀린 ▲: 오렌지 바람 띠(일반 120) (t137h_wr)
AST = [dict(p=(1530.0, 410.0), v=(0.0, 0.0), phase=0.0), dict(p=(1020.0, 448.0), v=(0.0, 0.0), phase=0.0)]   # 정지 소행성 BlockAsteroid1·2: 본 맵 1 Goal 길(오른쪽 끝 돌아오는 호 · 펄서 돌아 오른쪽 직선) 막기, 중력 없음 → tess_goal 0
FUEL = 0.41; TESS_FUEL = 0.53
ROOM_P = (4000.0, 0.0)
_S = 76  # 달 위상 shift(프레임, t137h_join)
ROOM = dict(entry=(178.55, 370.88), vel=(156.97, 30.91), pc=(639.52, 337.38), pcls=0,
            moons=[{'cls': 1, 'R': 114.85, 'w': 3.141592653589793, 'ph': 1.03942 + 3.141592653589793*_S/60},
                   {'cls': 2, 'R': 164.79, 'w': -1.5707963267948966, 'ph': 1.22028 - 1.5707963267948966*_S/60}])
PTS_L = [(708.0, 132.0), (708.0, 540.0), (876.0, 180.0)]    # ● · ▲ · ◆(답) — 방 로컬
ANSWER = 2
STAR = (440.0, 600.0)   # 별/WIN 0.266 (박자 ÷2 뒤, 자리 그대로)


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
TESS_L = 13; TESS_A = 68; TESS_N = 22; TESS_CORE = 352; ROOM_A = 20; ROOM_N = 6   # 코어 352 → 방 밀기 [372, 378) (t137h_rob: L 19 · A0 41 · N0 14 · A1 41 · N1 25) — INBOX 2026-12-18 박자 ÷2
LAUNCH = 129; SOL = (251, 262); STAR_LAUNCH = 123; STAR_SOL = (129, 134)   # 본 맵 2 띠 기본 L 12 · A 30 · N 13 / 별 L 6 · A 96 · N 8 (t137h_band)
