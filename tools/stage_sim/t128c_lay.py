# T128c Stage 88 배치(씬 값과 같게 유지). 본 맵 1 + 방 = main1(), 본 맵 2 = main2(k).
import math
SHIP = (99.3, 255.4); V0 = (109.7, 25.2)
PER = 480
DEP = dict(p=(297.5, 440.7), kind='deploy', aim=245.9, reach=170.6, period=PER, phase=3.5, dep=dict(kind='storm', r=42))  # 설치탄 → 플라즈마 폭풍(출발 길 위)
G = (636.0, 564.0)
OH = (400.0, 324.0)                     # 주황 블랙홀(본 맵 1만)
ROOM_P = (4000.0, 0.0)
ENTRY = (107.8, 449.3); EVEL = (168.5, -6.4)
ROOM_PC = (443.3, 314.3); ROOM_PCLS = 0  # 방 행성 S(정지)
MOON_W = 2*math.pi/(PER/60.0)           # 방 달 주기 480f = 설치탄 주기
ROOM_MOON = dict(cls=1, R=154.0, w=MOON_W, ph=0.0)   # 방 달 M
ROOM_K = 245                              # 방 표(ph 0)에서 E' = E + ROOM_K
PTS_L = [(852.0, 300.0), (636.0, 276.0), (540.0, 132.0)]   # ● 자기장(답) · ▲ 반사판 · ◆ 행성 S (로컬)
ANSWER = 0
MAG = dict(p=(494.5, 464.4), cls=1, ab='mag', spin=-1)   # 답 ●(P0): 오렌지 자기장 행성 M(반시계)
REFL = dict(p=(915.0, 442.2), ang=-1.3, len=120.0)                            # 틀린 ▲(P1): 오렌지 반사판
PS = dict(p=(720.8, 398.0), cls=0)                             # 틀린 ◆(P2): 오렌지 행성 S
FUEL = 0.9; TESS_FUEL = 0.9
WB = (0, 0, 1152, 648)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])
def dep(off=False): return dict(DEP, item='ability_off') if off else dict(DEP)


def room_moon(k=None):
    k = ROOM_K if k is None else k
    return dict(ROOM_MOON, c=gl(ROOM_PC), ph=ROOM_MOON['w']*k/60.0)


def main1(room=True, k=None, **kw):
    return dict(ship=SHIP, v0=V0, wb=WB, fuel=TESS_FUEL, turret=[dep()],
                planets=[dict(p=gl(ROOM_PC), cls=ROOM_PCLS)], moons=[room_moon(k)],
                tess=dict(hole=[kw.pop('oh', OH)], room=dict(p=ROOM_P, size=(1152, 648), entry=ENTRY, vel=EVEL) if room else None,
                          points=[gl(p) for p in PTS_L]), **kw)


def elements():
    return [dict(planets=[dict(MAG)]), dict(refl=[dict(REFL)] if REFL else []), dict(planets=[dict(PS)] if PS else [])]


def main2(k, **kw):
    """k = 포인트(−1 = 요소 없음)."""
    kw.setdefault("G", G)
    lay = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, turret=[dep()], planets=[], moons=[]); lay.update(kw)
    for key, v in (elements()[k] if k >= 0 else {}).items():
        lay[key] = list(v) + list(lay.get(key, []))
    return lay

# 해법(엔진 export와 같게): 본 맵 1 출발 L, 방 밀기 = 코어 frame + ROOM_A 부터 ROOM_N. 본 맵 2 = MAIN2 frame.
TESS_L = 208; ROOM_A = 0; ROOM_N = 30         # 코어 frame 274 → 방 밀기 [274, 304] → ●
LAUNCH = 150; SOL = (0, 33); STAR_SOL = (0, 40)  # 기본 [150, 183] · 별 [150, 190]
ITEM = (20, 0, 33)                             # 설치탄 능력 무효: L 20 [20, 53]
STAR = (544.0, 364.0)
