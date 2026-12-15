# T132d Stage 94 배치(씬 값과 같게 유지). Stage 83 틀을 위아래로 뒤집고(y -> 648-y) FRB·자이언트 제트·공전 폭풍·방 달을 더함.
# 본 맵 1 + 방 = main1(), 본 맵 2 = main2(k). 기호: H = 648.
H = 648.0
def fy(p): return (p[0], H - p[1])
SHIP = (77.5, 607.3); V0 = (10.2, -124.1)
RAIL = [fy(q) for q in [(223.2, 312.1), (281.1, 373.8), (370.3, 381.0)]]
PM = fy((815.4, 392.7))
G = fy((1044.0, 396.0))
OH = fy((680.0, 220.0))
ROOM_P = (4000.0, 0.0)
ENTRY = fy((174.8, 369.4)); EVEL = (144.5, 77.7)
ROOM_PM = fy((534.1, 444.5)); ROOM_CLS = 1
ROOM_MOON = dict(cls=1, R=184.0, w=0.917, ph=-0.1795)   # 방 행성 둘레 달 M (ph = 스테이지 frame 0 각)
PTS_L = [fy(q) for q in [(680.0, 248.0), (840.0, 152.0), (536.0, 152.0)]]
ANSWER = 1
PS = dict(p=fy((945.3, 282.8)), cls=0)
WIND = dict(p=fy((506.9, 370.7)), size=(280.0, 110.0), ang=87.48)
REFL = dict(p=fy((679.3, 533.4)), ang=-0.8657, len=120.0)
FRB = dict(p=(281.2, 547.4), cls=0, phase=0.0)     # FRB 행성 S(출발 길 곁, 파면 사이에 길 입구로)
JET = dict(p=(943.3, 548.6), cls=0, dir=-110.1, phase=2.61)   # 자이언트 제트 행성 S(빔이 띠 뒤 길을 박자로 끊음)
STORM = dict(orbit=(815.4, 255.3, 88.0, -0.388, 3.938), r=40.0)   # 행성 M 둘레 공전 폭풍
STORM2 = dict(p=(260.0, 400.0), r=40.0)   # 고정 폭풍(길 입구 아래 — FRB 강화로 길을 놓친 낮은 길을 막음)
FUEL = 0.7; TESS_FUEL = 1.5
WB = (0, 0, 1152, 648)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def base(**kw):
    pl = [dict(p=PM, cls=1), dict(p=gl(ROOM_PM), cls=ROOM_CLS)]
    if FRB: pl.append(dict(FRB, ab='frb'))
    if JET: pl.append(dict(JET, ab='giant'))
    d = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, rail=[dict(pts=list(RAIL))], planets=pl)
    if STORM: d['storm'] = [dict(STORM)] + ([dict(STORM2)] if STORM2 else [])
    if ROOM_MOON: d['moons'] = [dict(c=gl(ROOM_PM), cls=ROOM_MOON['cls'], R=ROOM_MOON['R'], w=ROOM_MOON['w'], ph=ROOM_MOON['ph'])]
    d.update(kw); return d


def main1(room=True, **kw):
    return base(fuel=TESS_FUEL, tess=dict(hole=[kw.pop('oh', OH)], room=dict(p=ROOM_P, size=(1152, 648), entry=ENTRY, vel=EVEL) if room else None,
                                          points=[gl(p) for p in PTS_L]), **kw)


def elements():
    return [dict(refl=[dict(REFL)]), dict(wind=[dict(WIND)]), dict(planets=[dict(PS)])]   # ● 반사판 · ▲ 바람 띠(답) · ◆ 행성 S


def main2(k, **kw):
    kw.setdefault("G", G); lay = base(**kw)
    for key, v in (elements()[k] if k >= 0 else {}).items():
        lay[key] = list(lay.get(key, [])) + list(v)
    return lay

TESS_L = 49; ROOM_A = 0; ROOM_N = 40
LAUNCH = 63; SOL = (361, 392)
STAR_LAUNCH = 75; STAR_SOL = (358, 394)
STAR = (688.0, 332.0)
