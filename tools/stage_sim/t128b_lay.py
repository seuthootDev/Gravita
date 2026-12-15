# T128b Stage 87 배치(씬 값과 같게 유지). 본 맵 1 + 방 = main1(), 본 맵 2 = main2(k).
import math
SHIP = (98.3, 475.3); V0 = (168.1, -0.3)
GUN = dict(p=(639.9, 133.0), kind='gun', aim=108.22, reach=135.0, period=300, phase=4.35, target=0, up=True)   # 중력건 → 오렌지 행성 M(planets 0)
G = (492.0, 396.0)
OH = (401.0, 475.0)                     # 주황 블랙홀(본 맵 1만)
ROOM_P = (4000.0, 0.0)
ENTRY = (184.5, 384.2); EVEL = (151.2, 68.6)
ROOM_PC = (476.0, 303.0); ROOM_PCLS = 0  # 방 행성 S(정지)
MOON_W = 2*math.pi/5.0                  # 방 달 주기 300f = 건 주기
ROOM_MOON = dict(cls=2, R=147.7, w=MOON_W, ph=0.0)   # 방 달 L
ROOM_K = -25                            # 방 표(ph 0)에서 E' = E + ROOM_K — 답 L 창을 본 맵 1 건 고리(f 96~275)에 맞춤
PTS_L = [(636.0, 564.0), (732.0, 420.0), (900.0, 492.0)]   # ● 행성 M(답) · ▲ 자기장 · ◆ 반사판 (로컬)
ANSWER = 0
PM = (582.0, 308.8)                     # 답 ●(P0): 오렌지 행성 M
MAG = dict(p=(716.8, 475.3), cls=0, ab="mag", spin=1)   # 틀린 ▲(P1): 오렌지 자기장 행성 S(시계) — 출발 길 위
REFL = dict(p=(876.5, 472.5), ang=1.24, len=120.0)   # 틀린 ◆(P2): 오렌지 반사판 — 출발 길 끝
FUEL = 0.75; TESS_FUEL = 0.9
WB = (0, 0, 1152, 648)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])
def gun(off=False): return dict(GUN, item='ability_off') if off else dict(GUN)


def room_moon(k=None):
    k = ROOM_K if k is None else k
    return dict(ROOM_MOON, c=gl(ROOM_PC), ph=ROOM_MOON['w']*k/60.0)


def main1(room=True, k=None, **kw):
    # 본 맵 1: 행성 M은 트리 밖(윤곽) → 건 효과 없음(시뮬에서는 건 능력 끔 = 몸체만)
    return dict(ship=SHIP, v0=V0, wb=WB, fuel=TESS_FUEL, turret=[gun(True)],
                planets=[dict(p=gl(ROOM_PC), cls=ROOM_PCLS)], moons=[room_moon(k)],
                tess=dict(hole=[kw.pop('oh', OH)], room=dict(p=ROOM_P, size=(1152, 648), entry=ENTRY, vel=EVEL) if room else None,
                          points=[gl(p) for p in PTS_L]), **kw)


def elements():
    return [dict(planets=[dict(p=PM, cls=1)]), dict(planets=[dict(MAG)] if MAG else []), dict(refl=[dict(REFL)] if REFL else [])]


def main2(k, **kw):
    """k = 포인트(−1 = 요소 없음). 답이 아니면 건 대상(행성 M)이 free → 건 효과 없음."""
    kw.setdefault("G", G)
    lay = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, turret=[gun(k != ANSWER)], planets=[], moons=[]); lay.update(kw)
    for key, v in (elements()[k] if k >= 0 else {}).items():
        lay[key] = list(v) + list(lay.get(key, []))
    return lay

# 해법(엔진 export와 같게): 본 맵 1 출발 L, 방 밀기 = 코어 frame + ROOM_A 부터 ROOM_N. 본 맵 2 = MAIN2 frame.
TESS_L = 160; ROOM_A = 0; ROOM_N = 30          # 코어 frame 215 → 방 밀기 [215, 245] → ●
LAUNCH = 20; SOL = (12, 27); STAR_SOL = (12, 31)   # (A, N): 기본 [32, 59] · 별 [32, 63] (T132s)
STAR = (421.0, 300.0)   # T132s: (420,252) → 별 N 28~34
