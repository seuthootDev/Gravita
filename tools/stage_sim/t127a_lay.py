# T127a Stage 81 배치(씬 값과 같게 유지). 본 맵 1 + 방 = MAIN1, 본 맵 2 = main2(k).
SHIP = (122.3, 352.9); V0 = (122.2, 3.2)
PM = (722.9, 197.8)                      # 행성 M(벽)
BH = (780.0, 520.0)                      # 주황 블랙홀
G = (940.0, 280.0)
TU = [dict(p=(852.9, 508.4), kind='laser', aim=-151.7, reach=267.0, period=240, phase=0.6),
      dict(p=(1037.8, 566.2), kind='laser', aim=-154.8, reach=390.8, period=240, phase=3.5667)]
ROOM_P = (4000.0, 0.0)
ENTRY = (95.1, 243.7); EVEL = (123.3, 5.6)
ROOM_PM = (578.5, 485.1)                 # 방 행성 M (로컬)
PTS_L = [(696.0, 392.0), (856.0, 456.0), (1064.0, 488.0)]   # ● 짧게 · ▲ 중간 · ◆ 길게 (로컬)
ANSWER = 1
REFL = dict(p=(864.0, 134.8), ang=-0.4751, len=120.0)
PS = dict(p=(439.0, 403.0), cls=0)       # 틀린 포인트: 오렌지 행성 S(길 아래로 끌어내림)
WIND = dict(p=(781.5, 329.6), size=(160.0, 90.0), ang=180.0)   # 틀린 포인트: 오렌지 바람 띠(거꾸로 붊)
FUEL = 0.85; TESS_FUEL = 1.5
WB = (0, 0, 1152, 648)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def base(**kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, planets=[dict(p=PM, cls=1), dict(p=gl(ROOM_PM), cls=1)], turret=[dict(t) for t in TU])
    d.update(kw); return d


def main1(room=True):
    return base(fuel=TESS_FUEL, tess=dict(hole=[BH], room=dict(p=ROOM_P, size=(1152, 648), entry=ENTRY, vel=EVEL) if room else None,
                                          points=[gl(p) for p in PTS_L]))


def elements():
    return [dict(planets=[dict(PS)]), dict(refl=[dict(REFL)]), dict(wind=[dict(WIND)])]


def main2(k, **kw):
    kw.setdefault("G", G); lay = base(**kw)
    for key, v in elements()[k].items():
        lay[key] = list(lay.get(key, [])) + list(v)
    return lay
