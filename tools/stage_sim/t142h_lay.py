# T142h Stage 118 배치(씬 값과 같게 유지, sim37). 1600x756, 박자: 원본 폭풍 셋이 허리케인 둘레 공전 360f(셋 → 120f마다 같은 모양) · 반복 FRB 180f.
# 본 맵 1 = 출발 → 공전 폭풍 사이 → 허리케인 바깥 고리가 꺾음 → 주황 블랙홀. 방 = 행성 S + 달 L 하나(주기 4초).
# 본 맵 2 = 같은 출발 → 고리 → 오렌지 바람 띠(답 ◆)가 위로 돌림 → 반복 FRB 파면 → 가속 반사판 → Goal.
# 탐색: t142h_g1(본 맵 1) → t142h_g2(본 맵 2) → t128broom PER=240 NF=30(방) → t142h_join(달 위상 +134f) → t142h_x wr(틀린 요소). 확인 = t142h_x.py
import math, json
_c = json.load(open(__file__.replace('t142h_lay.py', 't142h_c2.json')))
SHIP = tuple(_c['S']); V0 = tuple(_c['v0'])
WB = (0, 0, 1600, 756); VMAX = 600.0
HURR = dict(p=tuple(_c['hu']), r=40.0, strong=True, spin=_c['hs'])
STORM = dict(R=_c['sR'], w=_c['sw'], ph=_c['sph'], n=_c['ns'])   # 원본 폭풍 n개, 허리케인 중심 공전
FRB = dict(p=tuple(_c['frb']), cls=_c['frbc'], ab='frb', strong=True, phase=_c['frbph'])
REFL = dict(p=tuple(_c['rf']), ang=_c['rfa'], len=_c['rfl'], boost=True)
OH = tuple(_c['oh'])
G = tuple(_c['G'])
WBELT = dict(p=tuple(_c['wb']), size=tuple(_c['wbs']), ang=_c['wba'])   # 답 ◆: 오렌지 바람 띠(일반 세기)
MAGP = dict(p=(981.9, 541.7), cls=1, ab='mag', spin=1)   # 틀린 ●: 오렌지 자기장 행성 dict(p, cls, ab='mag', spin) (t142h_x wr)
OREF = dict(p=(1142.4, 539.8), ang=1.6272, len=117.1)   # 틀린 ▲: 오렌지 반사판 dict(p, ang, len) (t142h_x wr)
FUEL = 0.8; TESS_FUEL = 1.0
ROOM_P = (4000.0, 0.0)
_r = json.load(open(__file__.replace('t142h_lay.py', 't142h_room.json')))
_S = 134  # 달 위상 shift(프레임, t142h_join)
ROOM = dict(entry=tuple(_r['cfg']['entry']), vel=tuple(_r['cfg']['vel']), pc=tuple(_r['cfg']['pc']), pcls=_r['cfg']['pcls'],
            moons=[dict(cls=m['cls'], R=m['R'], w=m['w'], ph=m['ph'] + m['w']*_S/60) for m in _r['cfg']['moons']])
PTS_L = [tuple(_r['w1']), tuple(_r['w2']), tuple(_r['ans'])]    # ● · ▲ · ◆(답) — 방 로컬
ANSWER = 2
STAR = (1102.0, 420.2)   # 별/WIN 0.22, 기본 해법은 안 먹음 (t142h_star)


def gl(p): return (ROOM_P[0] + p[0], ROOM_P[1] + p[1])


def storms(item=None):
    h = HURR['p']
    return [dict(orbit=(h[0], h[1], STORM['R'], STORM['w'], STORM['ph'] + 2*math.pi*k/STORM['n']), r=40.0, item=item) for k in range(STORM['n'])]


def base(hu_item=None, frb_item=None, refl_item=None, **kw):
    d = dict(ship=SHIP, v0=V0, wb=WB, vmax=VMAX, fuel=FUEL, planets=[dict(FRB, item=frb_item)], moons=[],
             storm=storms() + [dict(HURR, item=hu_item)], refl=[dict(REFL, item=refl_item)])
    d.update(kw); return d


def main2(k=ANSWER, **kw):
    kw.setdefault('G', G); lay = base(**kw)
    if k == 0: lay['planets'] = lay['planets'] + [dict(MAGP)]
    if k == 1: lay['refl'] = lay['refl'] + [dict(OREF)]
    if k == 2: lay['wind'] = [dict(WBELT)]
    return lay


def main1(oh=None, room=True, **kw):
    lay = base(fuel=TESS_FUEL, **kw)
    tess = dict(hole=[oh or OH], room=None, points=[])
    if room:
        lay['planets'] = lay['planets'] + [dict(p=gl(ROOM['pc']), cls=ROOM['pcls'])]
        lay['moons'] = [dict(c=gl(ROOM['pc']), cls=m['cls'], R=m['R'], w=m['w'], ph=m['ph']) for m in ROOM['moons']]
        tess.update(room=dict(p=ROOM_P, size=(1152, 648), entry=ROOM['entry'], vel=ROOM['vel']), points=[gl(p) for p in PTS_L])
    lay['tess'] = tess
    return lay

# 해법(엔진 export와 같게): 본 맵 1 = 출발 L, 밀기 [L+A1, L+A1+N1) · 방 밀기 = 코어 frame + ROOM_A부터 ROOM_N. 본 맵 2 = 출발 LAUNCH, 밀기 SOL 절대 frame.
TESS_L = 24; TESS_A = 46; TESS_N = 37; TESS_CORE = 297; ROOM_A = 20; ROOM_N = 15   # 코어 297 → 방 밀기 [317, 332) → ◆ (t142h_pick tess: 띠 L 22 · A 22 · N 21 · 방 21)
LAUNCH = 31; SOL = (90, 131); STAR_LAUNCH = 151; STAR_SOL = (232, 277)   # t142h_pick main2: 기본 띠 L 22 · A 26 · N 22 / 별 L 16 · A 28 · N 10
