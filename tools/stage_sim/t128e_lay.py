# T128e Stage 90 배치(씬 값과 같게 유지). 본 맵 1 + 방 = main1(), 본 맵 2 = main2(k). 큰 맵 1920×756, 피날레 = 오른쪽.
import math
SHIP = (149.3, 255.5); V0 = (103.3, 20.7)
BHP = (659.5, 181.4)                               # 보라 블랙홀(본 맵 1·2, 지름길 = 약화)
E = (852.0, 420.0); FIN_R = 60.0                   # 피날레 진입 원
G = (1164.0, 540.0)                                # Goal(피날레 끝)
FUEL = 0.6; TESS_FUEL = 1.0
WB = (0, 0, 1920, 756)
OPL = dict(p=(565.2, 527.8), cls=2)                # 답 ●(P0): 오렌지 행성 L
FIN = dict(bh=[(1307.5, 416.0)], planets=[dict(p=(774.4, 486.0), cls=0, ab='blue', dir=-49.2)])   # 피날레: 블루 제트 → 블랙홀 휘돌기
LASER = dict(p=(225.0, 420.0), kind='laser', aim=-90.0, reach=260.0, period=90, phase=0.0)   # 출발 직선을 끊음(창 63/90)


def turrets(): return [dict(LASER)] if LASER else []


def base(**kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, planets=[dict(p) for p in FIN['planets']], bh=[BHP] + list(FIN['bh']), turret=turrets(), moons=[],
             fin=dict(p=E, r=FIN_R, vmax=900.0))
    d.update(kw); return d


def main2(k=0, **kw):
    kw.setdefault('G', G); lay = base(**kw)
    if k == 0: lay['planets'] = [dict(OPL)] + lay['planets']
    return lay


OH = (671.9, 431.6)                                # 주황 블랙홀(본 맵 1만) — t128eh.py
ROOM_P = (4000.0, 0.0)
PER = 240                                          # 방 달 1 주기(달 2 = PER/2)
ROOM = dict(entry=(136.5, 366.3), vel=(163.9, 37.3), pc=(541.0, 240.6), pcls=0,      # t128eroom.py PER=240 seed 2
            moons=[dict(cls=1, R=135.1, w=2*math.pi/4.0, ph=0.0), dict(cls=2, R=195.5, w=-2*math.pi/2.0, ph=2.9588)])
PTS_L = [(804.0, 540.0), (972.0, 468.0), (756.0, 372.0)]   # ● 행성 L(답) · ▲ 바람 띠 · ◆ 자기장 (방 로컬)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def main1(oh=None, room_on=True, **kw):
    lay = base(fuel=TESS_FUEL, **kw); lay.pop('fin', None)
    tess = dict(hole=[oh or OH], room=None, points=[])
    if room_on and ROOM:
        lay['planets'] = lay['planets'] + [dict(p=gl(ROOM['pc']), cls=ROOM['pcls'])]
        lay['moons'] = [dict(c=gl(ROOM['pc']), cls=m['cls'], R=m['R'], w=m['w'], ph=m['ph']) for m in ROOM['moons']]
        tess.update(room=dict(p=ROOM_P, size=(1152, 648), entry=ROOM['entry'], vel=ROOM['vel']), points=[gl(p) for p in PTS_L])
    lay['tess'] = tess
    return lay

WIND = dict(p=(495.1, 292.8), size=(240.0, 120.0), ang=42.8, acc=300.0)   # 틀린 ▲(P1): 오렌지 바람 띠(진입 원 쪽으로 붊)
MAG = dict(p=(376.8, 403.7), cls=1, ab='mag', spin=1)   # 틀린 ◆(P2): 오렌지 자기장 행성 M(시계)


def main2k(k, **kw):
    lay = main2(-1, **kw)
    if k == 0: lay['planets'] = [dict(OPL)] + lay['planets']
    if k == 1: lay['wind'] = [dict(WIND)]
    if k == 2: lay['planets'] = [dict(MAG)] + lay['planets']
    return lay
