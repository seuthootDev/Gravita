# T127e Stage 85 배치(씬 값과 같게 유지). 본 맵 1 + 방 = main1(), 본 맵 2 = main2(k). 큰 맵 1728×756(왼쪽 퍼즐, 오른쪽 피날레).
SHIP = (168.8, 406.5); V0 = (114.1, -20.4)
CH = (311.4, 381.1)                     # 충전 정거장(출발 직선 위)
PM = (728.9, 182.6)                     # 행성 M(휘는 호 — 속력이 휨을 정함)
E = (852.0, 180.0); X = (1250.0, 700.0)  # 답: 오렌지 웜홀 짝(입구 E → 출구 X = 피날레 진입)
TU = [dict(p=(470.0, 560.0), kind='laser', aim=-90.0, reach=260.0, period=120, phase=0.0)]
# 피날레(본 맵 2에만 쓰이는 자리, 출발 때부터 켜짐): 바람 띠 → 파랑 웜홀 둘 → Goal
BELT = dict(p=(1313.0, 558.6), size=(250.0, 120.0), ang=-66.0, acc=396.0)
W1 = (1374.9, 419.4); W1O = (1564.8, 583.0); W2 = (1612.8, 475.1); W2O = (1438.6, 496.5)
G = (1518.3, 317.5)
FIN = dict(p=X, r=60.0, vmax=900.0)
FUEL = 0.7; TESS_FUEL = 1.5
WB = (0, 0, 1728, 756)


def worm(pairs):
    out = []
    for a, b in pairs:
        i = len(out); out += [dict(p=a, partner=i+1, off=(0.0, 0.0)), dict(p=b, partner=i, off=(0.0, 0.0))]
    return out


def base(**kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, fuel=FUEL, charger=[CH], planets=[dict(p=PM, cls=1)], turret=[dict(t) for t in TU],
             wind=[dict(BELT)], worm=worm([(W1, W1O), (W2, W2O)]), fin=dict(FIN))
    d.update(kw); return d


def elements():
    return [None, dict(wormpair=(E, X)), None]


def main2(k=1, **kw):
    kw.setdefault("G", G); lay = base(**kw)
    el = elements()[k] if k >= 0 else None
    if el and 'wormpair' in el:
        lay['worm'] = worm([el['wormpair'], (W1, W1O), (W2, W2O)])
    elif el:
        for key, v in el.items():
            lay[key] = list(lay.get(key, [])) + list(v)
    return lay

OH = (690.0, 480.0)                     # 주황 블랙홀(본 맵 1만, 레이저가 L 30%를 막음, 코어까지 ≤ 3.3초)
ROOM_P = (4000.0, 0.0)


def main1(room=True, **kw):
    from t127a_lay import ENTRY, EVEL, ROOM_PM, PTS_L
    oh = kw.pop('oh', OH)
    lay = base(fuel=TESS_FUEL, tess=dict(hole=[oh], room=dict(p=ROOM_P, size=(1152, 648), entry=ENTRY, vel=EVEL) if room else None,
                                        points=[(ROOM_P[0]+p[0], ROOM_P[1]+p[1]) for p in PTS_L]), **kw)
    lay['planets'] = list(lay['planets']) + [dict(p=(ROOM_P[0]+ROOM_PM[0], ROOM_P[1]+ROOM_PM[1]), cls=1)]
    return lay

PL_WRONG = (980.0, 320.0)                # 틀린 ●(P0): 오렌지 행성 L(E 오른쪽 아래 — 끌어 줄 듯 보임)
RF_WRONG = dict(p=(620.0, 300.0), ang=-0.3, len=120.0)   # 틀린 ◆(P2): 오렌지 반사판(출발 길 위 — 위로 튕겨 줄 듯 보임)
ANSWER = 1
STAR = (682.0, 68.0)   # T132s: (680,60) → (682,68)


def main2w(k, **kw):
    """k = 포인트 번호 → 본 맵 2 배치(0 행성 L, 1 웜홀 짝(답), 2 반사판)."""
    if k == 1: return main2(1, **kw)
    lay = main2(-1, **kw)
    if k == 0: lay['planets'] = list(lay['planets']) + [dict(p=PL_WRONG, cls=2)]
    if k == 2: lay['refl'] = [dict(RF_WRONG)]
    return lay
