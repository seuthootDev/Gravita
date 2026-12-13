# T128a Stage 86 배치(씬 값과 같게 유지). 본 맵 1 + 방 = main1(), 본 맵 2 = main2(k).
import math
SHIP = (218.5, 356.8); V0 = (144.5, -12.3)
TURRET = dict(p=(309.9, 563.2), kind='freeze', aim=-94.87, reach=283.4, period=240, phase=0.0)   # 빙결 포대(본 맵 1·2)
G = (636.0, 108.0)
OH = (720.0, 420.0)                     # 주황 블랙홀(본 맵 1만)
ROOM_P = (4000.0, 0.0)
ENTRY = (109.1, 421.6); EVEL = (153.0, 43.7)
ROOM_PC = (468.2, 324.5); ROOM_PCLS = 0  # 방 행성 S(정지)
MOON_W = 2*math.pi/4.0                  # 방 달 주기 240f = 포대 주기
ROOM_MOON = dict(cls=2, R=131.4, w=MOON_W, ph=0.0)   # 방 달 L — ph는 아래 ROOM_K로 정함
ROOM_K = -38                              # 방 표(ph 0)에서 E' = E + ROOM_K
PTS_L = [(684.0, 564.0), (828.0, 444.0), (972.0, 300.0)]   # ● 길게(답) · ▲ 중간 · ◆ 짧게 (로컬)
ANSWER = 0
PS = (492.5, 256.1)                     # 답 ●(P0): 오렌지 행성 S
MOON2 = dict(c=PS, cls=1, R=129.2, w=MOON_W, ph=5.1598)   # 답 요소 둘째: 오렌지 행성 S의 달 M(본 맵 2 frame 0부터)
REFL = dict(p=(675.8, 308.8), ang=0.46, len=120.0)   # 틀린 ▲(P1): 오렌지 반사판(출발 길 위 — 위로 튕길 듯)
WIND = dict(p=(843.1, 307.5), size=(240.0, 110.0), ang=-131.45)   # 틀린 ◆(P2): 오렌지 바람 띠(Goal 쪽으로 붊)
FUEL = 0.8; TESS_FUEL = 0.8
WB = (0, 0, 1152, 648)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def room_moon(k=None):
    k = ROOM_K if k is None else k
    return dict(ROOM_MOON, c=gl(ROOM_PC), ph=ROOM_MOON['w']*k/60.0)


def main1(room=True, k=None, **kw):
    return dict(ship=SHIP, v0=V0, wb=WB, fuel=TESS_FUEL, turret=[dict(TURRET)],
                planets=[dict(p=gl(ROOM_PC), cls=ROOM_PCLS)], moons=[room_moon(k)],
                tess=dict(hole=[kw.pop('oh', OH)], room=dict(p=ROOM_P, size=(1152, 648), entry=ENTRY, vel=EVEL) if room else None,
                          points=[gl(p) for p in PTS_L]), **kw)


def elements():
    return [dict(planets=[dict(p=PS, cls=0)], moons=[dict(MOON2)]),
            dict(refl=[dict(REFL)] if REFL else []), dict(wind=[dict(WIND)] if WIND else [])]


def main2(k, **kw):
    kw.setdefault("G", G)
    lay = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, turret=[dict(TURRET)], planets=[], moons=[]); lay.update(kw)
    for key, v in (elements()[k] if k >= 0 else {}).items():
        lay[key] = list(lay.get(key, [])) + list(v)
    return lay

# 해법(엔진 export와 같게): 본 맵 1 출발 L, 방 밀기 = 코어 frame + ROOM_A 부터 ROOM_N. 본 맵 2 = MAIN2 frame.
TESS_L = 0; ROOM_A = 0; ROOM_N = 0
LAUNCH = 0; SOL = (0, 0); STAR_SOL = (0, 0)
STAR = None
