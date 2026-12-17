# T132h Stage 98 배치(씬 값과 같게 유지). 틀 = Stage 84(t127d_lay)를 위아래로 뒤집음(y -> 648 - y, 자전 반대) + 큰 맵 1440x756.
# 본 맵 1 = 출발 -> (레이저·SGR) -> 펄서 × 중력건(행성 M) -> 주황 블랙홀. 방 = 행성 S + 달 둘. 본 맵 2 = 오렌지 자기장(답) -> 마그네타 곁 -> Goal.
# 탐색: t132h_s.py(본 맵 1) -> t132h_las.py(레이저) -> t132h_ps.py(틀린 요소) -> t128eroom.py PER=300(방) -> _t132h_al.py(달 위상 +249f). 확인 = t132h_x.py
import math
SHIP = (193.7, 368.8); V0 = (130.5, -32.7)
MGR = dict(p=(518.9, 173.4), cls=0, ab='magnetar', spin=1, phase=0.0)    # 마그네타 S(본 맵 1·2)
G = (732.0, 132.0)
MAGO = dict(p=(512.4, 413.8), cls=0, ab='mag', spin=-1)                    # 답 ◆: 오렌지 자기장 S(반시계)
PLO = dict(p=(673.1, 293.3), cls=2)                                         # 틀린 ●: 오렌지 행성 L
REFL = dict(p=(458.0, 277.3), ang=-2.554, len=120.0)                        # 틀린 ▲: 오렌지 반사판
FUEL = 0.8; TESS_FUEL = 1.0
WB = (0, 0, 1440, 756)
OH = (1229.1, 184.5)                                       # 주황 블랙홀(본 맵 1만). INBOX 2026-12-17 14:40: (1219.1,179.5) → 여기 — 아이템 없는 본 맵 1 Goal 길 3 → 0(`_tgoh.py`)
PL = dict(p=(1037.1, 117.6), cls=1)                 # 중력건 목표 행성(본 맵 1·2)
PULSAR = dict(p=(1047.0, 247.0), on=2.0, off=3.0, phase=1.4306)
GUN = dict(kind='gun', p=(1206.6, 111.4), aim=177.91, reach=119.7, period=300, phase=3.4184, up=True, target=1)
LASER = dict(kind='laser', p=(337.5, 287.2), aim=149.33, reach=160.0, period=150, phase=4.1993)
ROOM_P = (4000.0, 0.0)
ROOM = dict(entry=(134.8, 247.3), vel=(145.5, 87.1), pc=(517.2, 386.4), pcls=0,
            moons=[{'cls': 1, 'R': 103.6, 'w': 1.2566370614359172, 'ph': 5.215}, {'cls': 0, 'R': 167.3, 'w': -2.5132741228718345, 'ph': 5.8401}])
PTS_L = [(780.0, 468.0), (972.0, 132.0), (876.0, 324.0)]   # ● 행성 L · ▲ 반사판 · ◆ 자기장(답) — 방 로컬
ANSWER = 2


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def base(**kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, planets=[dict(MGR), dict(PL)], turret=[dict(LASER), dict(GUN)], pulsar=[dict(PULSAR)], moons=[])
    d.update(kw); return d


def main2(k=ANSWER, **kw):
    kw.setdefault('G', G); lay = base(**kw)
    if k == 0: lay['planets'] = lay['planets'] + [dict(PLO)]
    if k == 1: lay['refl'] = [dict(REFL)]
    if k == 2: lay['planets'] = lay['planets'] + [dict(MAGO)]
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

# 해법(엔진 export와 같게): 본 맵 1 출발 L, 방 밀기 = 코어 frame + ROOM_A 부터 ROOM_N. 본 맵 2 = 절대 frame.
TESS_L = 18; ROOM_A = 0; ROOM_N = 28
LAUNCH = 40; SOL = (70, 108); STAR_SOL = (130, 152)
STAR = (646.0, 160.0)
