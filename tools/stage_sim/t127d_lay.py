# T127d Stage 84 배치(씬 값과 같게 유지). 본 맵 1 + 방 = main1(), 본 맵 2 = main2(k).
SHIP = (193.7, 279.2); V0 = (130.5, 32.7)
MGR = dict(p=(518.9, 474.6), cls=0, ab='magnetar', spin=-1, phase=0.0)   # 마그네타 S(본 맵 1·2 모두, 반시계)
G = (732.0, 516.0)
OH = (745.0, 290.0)                     # 주황 블랙홀(본 맵 1만). INBOX 2026-12-17 14:40: (725,235) → 여기 — 아이템 없는 본 맵 1 Goal 길 0(`_t84oh2.py`, 이웃 ±10 모두 0), ▲ 윤곽과 안 겹침
ROOM_P = (4000.0, 0.0)
ENTRY = (135.9, 158.7); EVEL = (122.3, -67.7)
ROOM_PL = [((396.7, 164.1), 0), ((665.9, 238.1), 0)]   # 방 행성 S 둘(로컬) — 두 번 스윙
PTS_L = [(584.0, 296.0), (552.0, 120.0), (728.0, 104.0)]   # ● 톡(답) · ▲ 중간 · ◆ 길게 (로컬)
ANSWER = 0
MAGO = dict(p=(512.4, 234.2), cls=0, ab='mag', spin=1)   # 답 ●(P0): 오렌지 자기장 행성 S(시계 — 마그네타와 반대로 감음)
PMO = (647.9, 362.0)                    # 틀린 ▲(P1): 오렌지 행성 M(Goal 위 — 당겨 줄 듯 보임)
WIND = dict(p=(869.0, 450.7), size=(200.0, 110.0), ang=138.63)   # 틀린 ◆(P2): 오렌지 바람 띠(Goal 쪽으로 붊)
FUEL = 0.8; TESS_FUEL = 1.0
WB = (0, 0, 1152, 648)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def base(**kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, planets=[dict(MGR)] + [dict(p=gl(p), cls=c) for p, c in ROOM_PL])
    d.update(kw); return d


def main1(room=True, **kw):
    return base(fuel=TESS_FUEL, tess=dict(hole=[kw.pop('oh', OH)], room=dict(p=ROOM_P, size=(1152, 648), entry=ENTRY, vel=EVEL) if room else None,
                                          points=[gl(p) for p in PTS_L]), **kw)


def elements():
    return [dict(planets=[dict(MAGO)]), dict(planets=[dict(p=PMO, cls=1)]), dict(wind=[dict(WIND)])]


def main2(k, **kw):
    kw.setdefault("G", G); lay = base(**kw)
    for key, v in (elements()[k] if k >= 0 else {}).items():
        lay[key] = list(lay.get(key, [])) + list(v)
    return lay

# 해법(엔진 export와 같게): 본 맵 1 출발 L, 방 밀기 = 코어 frame + ROOM_A 부터 ROOM_N. 본 맵 2 = MAIN2 frame.
TESS_L = 60; ROOM_A = 0; ROOM_N = 7
LAUNCH = 60; SOL = (90, 126); STAR_SOL = (150, 170)
STAR = (660.0, 516.0)
