# T128d Stage 89 배치(씬 값과 같게 유지). 본 맵 1 + 방 = main1(), 본 맵 2 = main2(k).
import math
SHIP = (231.2, 215.8); V0 = (151.9, 48.8)
PM = dict(p=(867.1, 394.3), cls=1)                 # 행성 M(본 맵 1·2, 지름길 = 약화)
G = (944.0, 152.0)
FUEL = 0.6; TESS_FUEL = 0.85
WB = (0, 0, 1152, 648)
REFL = dict(p=(559.1, 331.2), ang=-2.81, len=120.0)   # 답 ●(P0): 오렌지 반사판
WORM = ((403.5, 314.9), (825.5, 229.6))            # 틀린 ▲(P1): 오렌지 웜홀 짝(입구 → 출구)
OPM = dict(p=(686.8, 303.8), cls=1)                # 틀린 ◆(P2): 오렌지 행성 M
OH = (842.0, 563.0)                                # 주황 블랙홀(본 맵 1만)
TANKER = dict(p=(600.0, 455.0), kind='tanker', aim=0.0, reach=380.0, period=300, phase=0.0)   # 아군 급유선(캡슐이 행성 M을 돌아 나오는 길을 마주 옴)
ROOM_P = (4000.0, 0.0)
PER = 300
ENTRY = (164.3, 299.8); EVEL = (111.5, 44.9)
ROOM_PC = (436.8, 201.3); ROOM_PCLS = 0              # 방 행성 S(정지)
ROOM_MOON = dict(cls=2, R=150.1, w=2*math.pi/(PER/60.0))   # 방 달 L(주기 300 = 급유선)
ROOM_D = 0                                            # 방 표(ph 0)의 E 창을 ROOM_D만큼 늦춤
PTS_L = [(588.0, 468.0), (756.0, 396.0), (612.0, 276.0)]   # ● 반사판(답) · ▲ 웜홀 짝 · ◆ 행성 M (로컬)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def turrets(): return [dict(TANKER)] if TANKER else []


def base(**kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, planets=[dict(PM)], turret=turrets(), moons=[])
    d.update(kw); return d


def main2(k=0, **kw):
    kw.setdefault('G', G); lay = base(**kw)
    if k == 0: lay['refl'] = [dict(REFL)]
    if k == 1: lay['worm'] = [dict(p=WORM[0], partner=1, off=(0.0, 0.0)), dict(p=WORM[1], partner=0, off=(0.0, 0.0))]
    if k == 2: lay['planets'] = [dict(OPM)] + lay['planets']
    return lay


def room_moon(d=None):
    d = ROOM_D if d is None else d
    return dict(ROOM_MOON, c=gl(ROOM_PC), ph=-ROOM_MOON['w']*d/60.0)


def main1(oh=None, room_on=True, d=None, **kw):
    lay = base(fuel=TESS_FUEL, **kw)
    lay['planets'] = lay['planets'] + [dict(p=gl(ROOM_PC), cls=ROOM_PCLS)]
    lay['moons'] = [room_moon(d)]
    lay['tess'] = dict(hole=[oh or OH], room=dict(p=ROOM_P, size=(1152, 648), entry=ENTRY, vel=EVEL) if room_on else None,
                       points=[gl(p) for p in PTS_L])
    return lay

# 해법(엔진 export와 같게): 본 맵 1 출발 L·밀기 [L+A, L+A+N1], 방 밀기 = 코어 frame(458)부터 ROOM_N. 본 맵 2 = MAIN2 frame.
TESS_L = 160; TESS_A = 205; TESS_N1 = 14; ROOM_N = 55     # tess_solution [365, 379, 458, 513] → ●
LAUNCH = 60; SOL = (150, 24); STAR_SOL = (150, 33)       # 기본 [210, 234] · 별 [210, 243]
ITEM = (60, 150, 6)                                      # 행성 M 약화: L 60 [210, 216]
STAR = (902.8, 137.3)
