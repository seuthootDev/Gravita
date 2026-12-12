# T127b Stage 82 배치(씬 값과 같게 유지). 본 맵 1 + 방 = main1(), 본 맵 2 = main2(k).
SHIP = (158.9, 399.7); V0 = (104.7, -33.9)
BH = (695.2, 256.6)                      # 보라 블랙홀(본 맵 1·2 모두)
PMO = (546.0, 422.1)                     # 오렌지 행성 M(답) — 블랙홀 반대편
G = (780.0, 348.0)
OH = (500.0, 60.0)                       # 주황 블랙홀(본 맵 1만)
PU = [dict(p=(601.9, 70.0), on=1.0, off=2.0, phase=0.0)]   # 펄서(본 맵 1 길 곁, 본 맵 2 WIN 길에서 268px 밖)
ROOM_P = (4000.0, 0.0)
ENTRY = (247.6, 360.1); EVEL = (146.1, 85.9)
ROOM_PM = (454.0, 203.2); ROOM_CLS = 1
PTS_L = [(456.0, 488.0), (664.0, 408.0), (760.0, 232.0)]   # ● 일찍 · ▲ 중간 · ◆ 늦게 (로컬)
ANSWER = 2
MAG = dict(p=(683.5, 130.3), cls=1, ab='mag', spin=-1)  # 틀린 포인트 ●: 오렌지 자기장 행성(블랙홀 쪽 — 더 당김)
REFL = dict(p=(633.4, 536.8), ang=1.053, len=120.0)     # 틀린 포인트 ▲: 오렌지 반사판(반대편이지만 무게 없음)
FUEL = 0.6; TESS_FUEL = 0.7
WB = (0, 0, 1152, 648)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def base(**kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, bh=[BH], planets=[dict(p=gl(ROOM_PM), cls=ROOM_CLS)], pulsar=[dict(p) for p in PU])
    d.update(kw); return d


def main1(room=True, **kw):
    return base(fuel=TESS_FUEL, tess=dict(hole=[kw.pop('oh', OH)], room=dict(p=ROOM_P, size=(1152, 648), entry=ENTRY, vel=EVEL) if room else None,
                                          points=[gl(p) for p in PTS_L]), **kw)


def elements():
    return [dict(planets=[dict(MAG)]), dict(refl=[dict(REFL)]), dict(planets=[dict(p=PMO, cls=1)])]


def main2(k, **kw):
    kw.setdefault("G", G); lay = base(**kw)
    for key, v in (elements()[k] or {}).items():
        lay[key] = list(lay.get(key, [])) + list(v)
    return lay

# 해법(엔진 export와 같게): 본 맵 1 출발 L, 방 밀기 = 코어 frame + ROOM_A 부터 ROOM_N. 본 맵 2 = MAIN2 frame.
TESS_L = 115; ROOM_A = 122; ROOM_N = 20
LAUNCH = 60; SOL = (60, 87); STAR_SOL = (60, 92)
STAR = (642.0, 332.0)
