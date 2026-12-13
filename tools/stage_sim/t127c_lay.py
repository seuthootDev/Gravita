# T127c Stage 83 배치(씬 값과 같게 유지). 본 맵 1 + 방 = main1(), 본 맵 2 = main2(k).
SHIP = (170.4, 291.7); V0 = (116.1, 44.9)
RAIL = [(223.2, 312.1), (281.1, 373.8), (370.3, 381.0)]   # 은하수 길(전역 = MilkyWay 노드 원점 0)
PM = (815.4, 392.7)                     # 행성 M(벽 — 길이 그쪽을 겨눔)
G = (1044.0, 396.0)
OH = (680.0, 220.0)                     # 주황 블랙홀(본 맵 1만)
ROOM_P = (4000.0, 0.0)
ENTRY = (174.8, 369.4); EVEL = (144.5, -77.7)
ROOM_PM = (534.1, 444.5); ROOM_CLS = 1
PTS_L = [(680.0, 248.0), (840.0, 152.0), (536.0, 152.0)]   # ● 짧게 · ▲ 중간 · ◆ 길게 (로컬)
ANSWER = 1
PS = dict(p=(945.3, 282.8), cls=0)     # 틀린 포인트 ●: 오렌지 행성 S
WIND = dict(p=(506.9, 370.7), size=(280.0, 110.0), ang=-87.48)   # 답 ▲: 오렌지 바람 띠(길 끝에서 위로 붊)
REFL = dict(p=(679.3, 533.4), ang=0.8657, len=120.0)              # 틀린 포인트 ◆: 오렌지 반사판
RESC = [dict(p=(949.9, 457.3), ang=-37.0, speed=12.0, len=120.0)]   # 구조 캡슐(선택, 본 맵 2 — 기본·별 길은 안 닿음)
FUEL = 0.6; TESS_FUEL = 1.5
WB = (0, 0, 1152, 648)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def base(**kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, rail=[dict(pts=list(RAIL))],
             planets=[dict(p=PM, cls=1), dict(p=gl(ROOM_PM), cls=ROOM_CLS)], rescue=[dict(r) for r in RESC])
    d.update(kw); return d


def main1(room=True, **kw):
    return base(fuel=TESS_FUEL, tess=dict(hole=[kw.pop('oh', OH)], room=dict(p=ROOM_P, size=(1152, 648), entry=ENTRY, vel=EVEL) if room else None,
                                          points=[gl(p) for p in PTS_L]), **kw)


def elements():
    return [dict(planets=[dict(PS)]), dict(wind=[dict(WIND)]), dict(refl=[dict(REFL)])]


def main2(k, **kw):
    kw.setdefault("G", G); lay = base(**kw)
    for key, v in (elements()[k] if k >= 0 else {}).items():
        lay[key] = list(lay.get(key, [])) + list(v)
    return lay

# 해법(엔진 export와 같게): 본 맵 1 출발 L, 방 밀기 = 코어 frame + ROOM_A 부터 ROOM_N. 본 맵 2 = MAIN2 frame.
TESS_L = 60; ROOM_A = 0; ROOM_N = 39
LAUNCH = 60; SOL = (246, 274); STAR_SOL = (273, 303)
STAR = (834.0, 298.0)
