# T95 sim21 = sim20 + run(shift=배열): 원소마다 지자기·SGR 위상 프레임 이동(L 훑기를 한 번에). 결과는 shift 0이면 sim20과 같다.
# (원본) T91 단원 10 시뮬 = sim19 + 마그네타(엔진 AbilityPlanet MAGNETAR + StageBase). planets 항목 ab='magnetar'(+ spin 1 = 화면 시계,
#  phase = SGR 위상 초). 중력·몸 충돌은 행성 등급 그대로.
#  자기장: 중심 거리 < 몸체 + MGR_MARGIN이면 자기장 행성과 같은 자리에서 회전, 각 = (turn*MAG_TURN + mturn*MGR_TURN)*DT
#    (turn = 자기장 행성·지자기 spin 합, mturn = 마그네타 spin 합). 출력 mgr_f = 마그네타 영역 프레임 수.
#  SGR 링: k = (f + round(phase*60)) % SGR_PERIOD, R(k) = 몸체 + k*SGR_STEP, 살아 있음 = R(k) < 영향권. 적분 뒤(자이언트 자리)
#    s1 = d(끝) − R(k), s0 = d(프레임 시작) − R(k−1): |s1| ≤ SGR_HALF_W 또는 (k ≥ 1, s0*s1 < 0) → 결과 14(SGR), 엔진 frames = fr − 1.
#    보호막이 막는다. ability_on=False·item 'ability_off'면 자기장·링 둘 다 끔.
#  피날레(lay['fin']): 진입 판정을 적분(+ 길) 바로 뒤로 옮김(엔진과 같게: 진입 프레임은 접촉·능력 없음). 진입 뒤에는
#    자기장 행성·마그네타 회전만(링·서리·열·구름·지자기 없음). boosters 항목 ab='magnetar'(+ spin)도 진입 뒤 중력 + 회전.
# T89 피날레(진짜 물리, 엔진 StageBase._finale_ride_step) = opt-in lay['fin'] = dict(p=(x,y), r=진입 반경, G=(x,y) 피날레 Goal,
#  vmax=900, maxf=600, boosters=[planet dict(cls, p, ab='blue', dir)]). 없으면 예전과 같다(lay['G'] 판정). 있으면 lay['G'] 판정 대신:
#  출발 뒤 중심 거리 < r(실패 검사보다 먼저) → 그 원소는 피날레: 추진 없음, 상한 vmax, 부스터 중력·블루 빔 켜짐(퍼즐 중엔 없음),
#  능력 영역(자기장·지자기·서리·열·요정·구름)·TGF 잠김·실패 검사·별 건너뜀. 중력·바람 띠·블루·FRB·반사판·정거장·은하수 길·웜홀은 그대로.
#  도착(G 거리 ≤ FIN_REACH 44) → 결과 1, 맵 밖 → 12, maxf → 13. 출력 fin_f = 진입(엔진 replay frames와 같은 fr 규약), fin_age = 끝난 나이.
# T80 단원 9 시뮬 = sim18 + 번개 제트 행성 셋(엔진 AbilityPlanet BLUE/GIANT/TGF + StageBase).
#  planets 항목 ab='blue'|'giant'|'tgf', dir = 빔 방향 도(0 = 오른쪽, 90 = 아래), phase = 초(자이언트·TGF).
#  빔 로컬: along = (r·d), side = (r × d), r = 우주선 중심 − 행성 중심. 안 = 몸체 ≤ along < 끝 그리고 |side| < JET_HALF_W.
#  블루: 끝 = 영향권 × BLUE_REACH, 프레임 시작 위치가 안이면 빔 방향 BLUE_ACCEL(바람 자리, 적분 전). 출력 jet_f = 받은 프레임 수.
#  자이언트: 끝 = 영향권, k = (f + round(phase*60)) % JET_PERIOD, k < GIANT_ON 이면 켜짐. 적분 뒤 위치가 켜진 빔 안이면 결과 11(JET),
#    엔진 frames = fr − 1(코로나와 같다). 보호막이 막는다(SHIELD_CODES).
#  TGF: 섬광 = k < TGF_FLASH. 프레임 시작 위치(길 위 아님)가 섬광 프레임에 d < 몸체 + TGF_MARGIN 이면 잠김 끝 = f + TGF_LOCK,
#    f < 잠김 끝이면 추진 없음(연료도 안 씀). 출력 lock_f = 출발 뒤 잠긴 프레임 수.
#  jet_on=False·ability_on=False·item 'ability_off'면 끔.
# T76a 단원 8 시뮬 = sim17 + 전파 돌풍 행성(엔진 AbilityPlanet FRB + StageBase._frb_accel).
#  planets 항목 ab='frb'(+ phase = 초): g = f + round(phase*60), 파면 번호 w = g // 180, 나이 k = g − w*180,
#    반경 R(k) = 몸체 + 4k, 살아 있음 = R(k) < 영향권. 지남 = 직전 프레임 시작 위치 거리 > R(k−1) 이고 이번 프레임 시작 위치 거리 ≤ R(k).
#    지나면 바깥 단위(행성 → 우주선) × FRB_PUSH / DT를 중력처럼 적분 전에 더한다(속도 상한 그대로). 파면 하나는 한 번만(frb_once).
#    출발 프레임의 직전 위치 = 출발 위치(준비 단계에 지난 파면은 안 민다). 길 위(그 프레임 시작에 탐)면 없음, 기억도 안 씀.
#  wind_on=False·ability_on=False·item 'ability_off'면 돌풍도 끔. frb_once=False = 같은 파면 다시 밀기(테스트 대조용).
#  출력 frb_n = 민 횟수, frb_f = 첫 밀림 프레임(-1 = 없음).
# T74 단원 8 시뮬 = sim16 + 바람(엔진 WindBelt.gd / AbilityPlanet WIND + StageBase._wind_accel).
#  wind = [dict(p=(x,y), size=(길이,폭), ang=도(바람 방향, 0 = 오른쪽, 90 = 아래), acc=120, item=None|'ability_off')]
#    판정 = 띠 로컬 좌표(−ang 회전) |lx| < 길이/2, |ly| < 폭/2. 가속 = (cos ang, sin ang) × acc.
#  planets 항목 ab='wind'(+ spin 1 = 화면 시계, −1 = 반시계): 고리 = 몸체 + WIND_MARGIN ≤ d < 영향권 × WIND_OUTER,
#    가속 = 접선(−ry, rx)/d × spin × WIND_ACCEL. 중력 배율 아이템은 바람에 곱하지 않는다(ability_off만 끔).
#  바람은 중력처럼 적분 전(그 프레임 시작 위치)에 더한다 → 속도 상한 그대로. 길 위(그 프레임 시작에 탐)면 없음.
#  wind_on=False = 바람 끔(ability_on=False도 끔). 출력 wind_f = 바람 받은 프레임 수.
# T65 단원 7 시뮬 = sim15 + 지자기 폭풍(엔진 GeoStorm.gd + StageBase._apply_abilities).
#  geo = [dict(p=(x,y), r=반경, flip=반주기 초, phase=초, item=None|'ability_off')]  중력·충돌 없음.
#    spin(f) = +1(시계) if (f + round(phase*60)) % (2h) < h else −1, h = round(flip*60). 중심 거리 < r면 자기장과 같이
#    속도를 spin × MAG_TURN × DT 돌린다(자기장 행성 spin과 합산, 서리 다음). 길 위(레일)면 건너뜀.
#  geo_on=False = 지자기 폭풍 끔(ability_on=False도 끔). 출력 geo_f = 영역 안 프레임 수.
# T64 단원 7 시뮬 = sim14 + 은하수 길(엔진 MilkyWay.gd + Ship.board/ride_step + StageBase).
#  rail = [dict(pts=[(x,y), ...])]  조절점(전역). 균일 Catmull-Rom(끝 점 복제) × SUBDIV 분할 폴리라인 + 누적 길이.
#    탑승: 타지 않은 프레임의 접촉 단계(반사판·정거장 다음)에서 중심 거리 < GATE_R + REACH면 입구 점으로 옮기고 속력 그대로(레일마다 한 번).
#    길 위(그 프레임 시작에 타고 있음): 중력 없음, 추진이면 연료 − DT·속력 += TH·DT(상한 vmax), s += 속력·DT,
#    s ≥ 길이면 끝 점 + 끝 접선 × 남은 거리로 내림. 길 위 프레임은 반사판·정거장·탑승 판정을 건너뛰고,
#    그 프레임 끝에 타고 있으면 능력 영역·열·구름도 건너뛴다. 위험물·코로나·Goal·맵 밖은 그대로.
#  rail_on=False = 레일 없음. 출력 board_f·exit_f(-1 = 없음).
# T63: 선택 인자 A3·B3 = 셋째 추진 구간(없으면 예전과 같음).
# T58 단원 6 시뮬 = sim13 + 태양·붉은 요정 행성·플라즈마 폭풍(엔진 Sun.gd / AbilityPlanet SPRITE / PlasmaStorm.gd + StageBase).
#  sun   = [dict(p=(x,y), period=초, on=초, phase=초, item=None)]  중력 = SUN 등급(배율 아이템 가능). 코로나 반경(frame) =
#          80 + 20 + 50*s, k = (f + round(phase*60)) % period_f, k < on_f 이면 s = clip(min(k, on_f-k)/12, 0, 1). period 0 = 늘 잔잔.
#          실패(결과 10 CORONA) = 선체 캡슐 축 거리 < 코로나 반경. frame++ 전 판정 → 엔진 frames = fr − 1. 몸체 충돌은 따로 없다.
#  planets 항목 ab='sprite'(+ fan=방향 도, 90 = 화면 아래): 영역 = 몸체+30 ≤ d < 영향권, 방향 차 ≤ 40°. 안이면 연료 += 0.25*DT
#          (상한 탱크), 열 += HEAT_RATE*0.8*DT(화염 영역도 안이면 HEAT_RATE). 화염과 같은 게이지. 출력 sprite_f.
#  storm = [dict(p=(x,y) 또는 orbit=(cx,cy,R,w,phase), r=반경)]  닿으면 결과 9(STORM), 판정 = 캡슐 vs r*0.85. 엔진 = fr + 1.
#  보호막은 CORONA·STORM도 막는다(SHIELD_CODES).
# T56 아이템 시뮬 = sim12 + 아이템(엔진 GameState.ITEMS + StageBase와 같은 식). 아이템을 안 쓰면 sim12와 같은 결과.
#  천체 아이템(배율, StageBase._item_mult): planets 항목 'item' = 'gravity_up'(×1.5) | 'gravity_down'(×0.5) |
#    'gravity_off'(×0) | 'gravity_invert'(×−1) | 'ability_off'(중력 그대로, 그 행성 능력만 끔).
#    블랙홀은 lay['bh_item'] = [아이템 또는 None, ...](bh 순서), 펄서는 pulsar 항목 'item', 구름은 clouds 항목 'item'='ability_off'.
#  우주선 아이템(ship=dict 또는 run(..., ship_items=(...))): 'fuel_boost' = 탱크 ×1.5(시작 연료·급유 상한·급유량 모두, 엔진
#    fuel_max를 늘림 → used는 늘린 탱크 기준), 'shield' = 첫 몸체 충돌(행성 2·소행성/위성 6·펄서 7) 통과.
#    통과: 깨진 뒤 막는 몸체와 겹친 동안 + 마지막 겹침 뒤 SHIELD_GRACE 프레임은 막는 몸체에 새로 들어가도 산다. 그 뒤 새로
#    들어가면 실패. 블랙홀(5)·맵 밖(4)·HEAT(8)는 막지 않는다. 출력 shield_f = 깨진 프레임(-1 = 안 깨짐).
#  프레임 비교(t30.py와 같음): Goal WIN = 시뮬 fr, 몸 충돌 = fr + 1, MAP_OUT·HEAT = fr − 1.
import numpy as np
from sim9 import PLANET, BH, DT, TH, REACH, HULL_R, AST_R, HB, _g, _seg_dist, ast_xy
from sim10 import WH_R
from sim12 import PULSAR, FROST_MARGIN, ICE_DRAG, HEAT_MARGIN, HEAT_RATE, HEAT_COOL, MAG_MARGIN, MAG_TURN, CH_R, CH_RATIO, \
    pulsar_on, reflect

MULT = {None: 1.0, 'gravity_up': 1.5, 'gravity_down': 0.5, 'gravity_off': 0.0, 'gravity_invert': -1.0, 'ability_off': 1.0}
FUEL_BOOST = 1.5
SHIELD_GRACE = 30
SHIELD_CODES = (2, 6, 7, 9, 10, 11, 14)
MGR_MARGIN = 60.0; MGR_TURN = 3.5; SGR_PERIOD = 300; SGR_STEP = 5.0; SGR_HALF_W = 8.0
SUN = (80, 340, 16.0e6, 60)
CORONA_CALM = 20.0; CORONA_FLARE = 70.0; FLARE_RAMP = 12
GATE_R = 20.0; SUBDIV = 16
WIND_ACCEL = 120.0; WIND_MARGIN = 30.0; WIND_OUTER = 0.7
FRB_PERIOD = 180; FRB_STEP = 4.0; FRB_PUSH = 120.0
JET_HALF_W = 20.0; JET_PERIOD = 240; BLUE_ACCEL = 300.0; BLUE_REACH = 0.6; GIANT_ON = 90
TGF_MARGIN = 90.0; TGF_FLASH = 12; TGF_LOCK = 60
FIN_REACH = 44.0
SPRITE_MARGIN = 30.0; SPRITE_HALF = np.radians(40.0); SPRITE_FUEL = 0.25; SPRITE_HEAT = 0.8


def corona_r(s, f):
    per = int(round(s.get('period', 4.0)*60)); on = int(round(s.get('on', 1.2)*60))
    k = 0.0
    if per > 0:
        kk = (f + int(round(s.get('phase', 0.0)*60))) % per
        if kk < on: k = min(1.0, max(0.0, min(kk, on - kk) / FLARE_RAMP))
    return SUN[0] + CORONA_CALM + (CORONA_FLARE - CORONA_CALM)*k


def rail_poly(pts):
    P = [np.asarray(p, float) for p in pts]; n = len(P); out = [P[0]]
    for i in range(n - 1):
        p, a, b, q = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, n-1)]
        for k in range(1, SUBDIV + 1):
            u = k / SUBDIV
            out.append(0.5*(2*a + (b-p)*u + (2*p - 5*a + 4*b - q)*u*u + (-p + 3*a - 3*b + q)*u**3))
    poly = np.array(out); cum = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(poly, axis=0).T))])
    return poly, cum


def rail_sample(poly, cum, s):
    last = len(poly) - 1
    i = np.clip(np.searchsorted(cum, s, side='right'), 1, last)
    seg = poly[i] - poly[i-1]; sl = np.hypot(seg[..., 0], seg[..., 1])
    d = seg / np.maximum(sl, 1e-12)[..., None]
    u = np.clip((s - cum[i-1]) / np.maximum(cum[i] - cum[i-1], 1e-9), 0, 1)
    pos = poly[i-1] + seg*u[..., None]
    return pos[..., 0], pos[..., 1], d[..., 0], d[..., 1]


def storm_xy(s, f):
    if 'orbit' in s:
        cx, cy, R, w, ph = s['orbit']; ang = ph + w*f*DT
        return cx + np.cos(ang)*R, cy + np.sin(ang)*R
    return s['p']


def run(lay, A, B, L=0, A2=None, B2=None, grav=True, maxf=2400, trace=False, lag=0, worm_on=True,
        pulsar_on_flag=True, refl_on=True, charger_on=True, ability_on=True, ship_items=(), A3=None, B3=None, rail_on=True, geo_on=True, wind_on=True, frb_once=True, jet_on=True, shift=None):
    A = np.atleast_1d(np.asarray(A)); B = np.atleast_1d(np.asarray(B)); n = len(A)
    SH = np.zeros(n, int) if shift is None else np.asarray(shift, int)
    if A2 is None: A2 = np.zeros(n, int); B2 = np.zeros(n, int)
    ship_items = set(ship_items) | set(lay.get('ship_items', ()))
    vmax = lay.get('vmax', 410.0); goal = lay.get('G'); star = lay.get('star')
    BB = []  # (x, y, body, radius, strength, min_dist, code, mult)
    for p in lay.get('planets', []):
        b, r, s, md = PLANET[p['cls']]; BB.append((p['p'][0], p['p'][1], b, r, s, md, 2, MULT[p.get('item')]))
    bh_item = lay.get('bh_item', [])
    for i, h in enumerate(lay.get('bh', [])):
        b, r, s, md = BH; BB.append((h[0], h[1], b, r, s, md, 5, MULT[bh_item[i] if i < len(bh_item) else None]))
    SU = lay.get('sun', [])
    for s_ in SU:
        b, r, s, md = SUN; BB.append((s_['p'][0], s_['p'][1], b, r, s, md, 10, MULT[s_.get('item')]))
    ST = lay.get('storm', [])
    W = lay.get('worm', []) if worm_on else []
    PU = lay.get('pulsar', []); RF = lay.get('refl', []) if refl_on else []
    CH = lay.get('charger', []) if charger_on else []
    RL = [rail_poly(r['pts']) for r in lay.get('rail', [])] if rail_on else []
    ride = np.full(n, -1); rs = np.zeros(n); rsp = np.zeros(n); rused = np.zeros((len(RL), n), bool)
    board_f = np.full(n, -1); exit_f = np.full(n, -1)
    wb = lay.get('wb', (0, 0, 1152, 648))
    fuel0 = float(lay['fuel']) * (FUEL_BOOST if 'fuel_boost' in ship_items else 1.0)
    x = np.full(n, float(lay['ship'][0])); y = np.full(n, float(lay['ship'][1]))
    vx = np.zeros(n); vy = np.zeros(n); rot = np.full(n, np.arctan2(lay['v0'][1], lay['v0'][0]))
    fuel = np.full(n, fuel0); res = np.zeros(n, int); fr = np.zeros(n, int)
    got = np.zeros(n, bool); peak = np.zeros(n); launched = False; tr = []
    cool = np.zeros((len(W), n), int); pend = np.full(n, -1); warped = np.zeros(n, int)
    charged = np.zeros((len(CH), n), bool); bounces = np.zeros(n, int); charge_f = np.full(n, -1); bounce_f = np.full(n, -1)
    AB = [(p['p'][0], p['p'][1], PLANET[p['cls']][0], p['ab'], p.get('spin', 1), PLANET[p['cls']][1], np.radians(p.get('fan', 90))) for p in lay.get('planets', [])
          if p.get('ab') and p.get('item') != 'ability_off'] if ability_on else []
    GEO = [g for g in lay.get('geo', []) if g.get('item') != 'ability_off'] if (ability_on and geo_on) else []
    geo_f = np.zeros(n, int)
    WB = [w for w in lay.get('wind', []) if w.get('item') != 'ability_off'] if (ability_on and wind_on) else []
    VEN = [(p['p'][0], p['p'][1], PLANET[p['cls']][0], PLANET[p['cls']][1], p.get('spin', 1)) for p in lay.get('planets', [])
           if p.get('ab') == 'wind' and p.get('item') != 'ability_off'] if (ability_on and wind_on) else []
    wind_f = np.zeros(n, int)
    FRB = [(p['p'][0], p['p'][1], PLANET[p['cls']][0], PLANET[p['cls']][1], int(round(p.get('phase', 0.0)*60))) for p in lay.get('planets', [])
           if p.get('ab') == 'frb' and p.get('item') != 'ability_off'] if (ability_on and wind_on) else []
    frb_last = np.full((len(FRB), n), -10**9); frb_n = np.zeros(n, int); frb_f = np.full(n, -1)
    prx = x.copy(); pry = y.copy()
    JET = [(p['ab'], p['p'][0], p['p'][1], PLANET[p['cls']][0], PLANET[p['cls']][1], np.cos(np.radians(p.get('dir', 0.0))),
            np.sin(np.radians(p.get('dir', 0.0))), int(round(p.get('phase', 0.0)*60))) for p in lay.get('planets', [])
           if p.get('ab') in ('blue', 'giant', 'tgf') and p.get('item') != 'ability_off'] if (ability_on and jet_on) else []
    jet_f = np.zeros(n, int); lock_f = np.zeros(n, int); lock_until = np.full(n, -1)
    MGR = [(p['p'][0], p['p'][1], PLANET[p['cls']][0], PLANET[p['cls']][1], int(round(p.get('phase', 0.0)*60))) for p in lay.get('planets', [])
           if p.get('ab') == 'magnetar' and p.get('item') != 'ability_off'] if ability_on else []
    mgr_f = np.zeros(n, int)
    CL = [c for c in lay.get('clouds', []) if c.get('item') != 'ability_off'] if ability_on else []
    has_fire = any(p.get('ab') in ('fire', 'sprite') and p.get('item') != 'ability_off' for p in lay.get('planets', [])) and ability_on
    heat = np.zeros(n); peak_heat = np.zeros(n); frost_f = np.zeros(n, int); mag_f = np.zeros(n, int); cloud_f = np.zeros(n, int); sprite_f = np.zeros(n, int)
    inS = np.zeros(n, bool)
    shield = 'shield' in ship_items
    sh = np.zeros(n, int) if shield else np.full(n, 2)  # 0 준비, 1 깨짐(통과 중), 2 없음
    last_in = np.full(n, -10**9); shield_f = np.full(n, -1); prev_ov = None
    FIN = lay.get('fin'); infin = np.zeros(n, bool); fin_f = np.full(n, -1); fin_e = np.full(n, -1); fin_age = np.full(n, -1)
    FBB = []; FJET = []; FMAG = []
    if FIN:
        FMAG = [(p['p'][0], p['p'][1], PLANET[p['cls']][0] + (MAG_MARGIN if p['ab'] == 'mag' else MGR_MARGIN), p.get('spin', 1), p['ab'] == 'mag')
                for p in lay.get('planets', []) if p.get('ab') in ('mag', 'magnetar') and p.get('item') != 'ability_off'] if ability_on else []
        for p in FIN.get('boosters', []):
            b, r, s, md = PLANET[p['cls']]; FBB.append((p['p'][0], p['p'][1], s, r, md))
            if p.get('ab') in ('mag', 'magnetar'):
                FMAG.append((p['p'][0], p['p'][1], b + (MAG_MARGIN if p['ab'] == 'mag' else MGR_MARGIN), p.get('spin', 1), p['ab'] == 'mag'))
            if p.get('ab') == 'blue':
                FJET.append((p['p'][0], p['p'][1], b, r, np.cos(np.radians(p.get('dir', 0.0))), np.sin(np.radians(p.get('dir', 0.0)))))
    for f in range(maxf):
        act = res == 0
        if not act.any(): break
        if f < L: continue
        if not launched:
            vx[:] = lay['v0'][0]; vy[:] = lay['v0'][1]; launched = True
        ax = np.zeros(n); ay = np.zeros(n)
        if grav:
            for (px, py, b, r, s, md, c, m) in BB:
                if m != 0.0:
                    gx, gy = _g(px, py, x, y, s, r, md); ax += gx*m; ay += gy*m
            for pu in PU:
                m = MULT[pu.get('item')]
                if pulsar_on_flag and pulsar_on(pu, f) and m != 0.0:
                    gx, gy = _g(pu['p'][0], pu['p'][1], x, y, PULSAR[2], PULSAR[1], PULSAR[3]); ax += gx*m; ay += gy*m
            for (px, py, s, r, md) in FBB:
                gx, gy = _g(px, py, x, y, s, r, md); ax += np.where(infin, gx, 0); ay += np.where(infin, gy, 0)
        for (px, py, b, gr, cd, sd) in FJET:
            rx = x - px; ry = y - py; al = rx*cd + ry*sd; sd_ = -rx*sd + ry*cd
            z = act & infin & (ride < 0) & (al >= b) & (al < gr*BLUE_REACH) & (np.abs(sd_) < JET_HALF_W)
            ax += np.where(z, cd*BLUE_ACCEL, 0); ay += np.where(z, sd*BLUE_ACCEL, 0)
        if WB or VEN:
            hit = np.zeros(n, bool)
            for w in WB:
                a_ = np.radians(w.get('ang', 0.0)); ca = np.cos(a_); sa = np.sin(a_); acc = w.get('acc', WIND_ACCEL)
                rx = x - w['p'][0]; ry = y - w['p'][1]; lx = rx*ca + ry*sa; ly = -rx*sa + ry*ca
                z = (np.abs(lx) < w['size'][0]/2) & (np.abs(ly) < w['size'][1]/2)
                ax += np.where(z, ca*acc, 0); ay += np.where(z, sa*acc, 0); hit |= z
            for (px, py, b, gr, spin) in VEN:
                rx = x - px; ry = y - py; d = np.hypot(rx, ry)
                z = (d >= b + WIND_MARGIN) & (d < gr*WIND_OUTER); dd = np.maximum(d, 1e-9)
                ax += np.where(z, -ry/dd*spin*WIND_ACCEL, 0); ay += np.where(z, rx/dd*spin*WIND_ACCEL, 0); hit |= z
            wind_f += act & (ride < 0) & hit
        if JET:
            hitj = np.zeros(n, bool)
            for (ab, px, py, b, gr, cd, sd, sh_) in JET:
                rx = x - px; ry = y - py
                if ab == 'blue':
                    al = rx*cd + ry*sd; sd_ = -rx*sd + ry*cd
                    z = act & (ride < 0) & (al >= b) & (al < gr*BLUE_REACH) & (np.abs(sd_) < JET_HALF_W)
                    ax += np.where(z, cd*BLUE_ACCEL, 0); ay += np.where(z, sd*BLUE_ACCEL, 0); hitj |= z
                elif ab == 'tgf' and (f + sh_) % JET_PERIOD < TGF_FLASH:
                    z = act & (ride < 0) & (np.hypot(rx, ry) < b + TGF_MARGIN)
                    lock_until = np.where(z, f + TGF_LOCK, lock_until)
            jet_f += hitj
        locked = act & ~infin & (f < lock_until); lock_f += locked
        for j, (px, py, b, gr, sh_) in enumerate(FRB):
            g = f + sh_; wv = g // FRB_PERIOD; k = g - wv*FRB_PERIOD
            r_now = b + k*FRB_STEP
            if r_now >= gr: continue
            r_prev = b + (k - 1)*FRB_STEP
            rx = x - px; ry = y - py; d = np.hypot(rx, ry)
            z = act & (ride < 0) & (d <= r_now) & (np.hypot(prx - px, pry - py) > r_prev)
            if frb_once: z &= frb_last[j] != wv
            dd = np.maximum(d, 1e-9)
            ax += np.where(z, rx/dd*FRB_PUSH/DT, 0); ay += np.where(z, ry/dd*FRB_PUSH/DT, 0)
            frb_last[j] = np.where(z, wv, frb_last[j]); frb_n += z
            frb_f = np.where(z & (frb_f < 0), f, frb_f)
        prx = np.where(act, x, prx); pry = np.where(act, y, pry)
        on = act & (((f >= A) & (f < B)) | ((f >= A2) & (f < B2)) | (((f >= A3) & (f < B3)) if A3 is not None else False)) & (fuel > 0) & ~locked & ~infin
        fuel = np.where(on, np.maximum(0, fuel - DT), fuel)
        ax = ax + np.where(on, np.cos(rot)*TH, 0); ay = ay + np.where(on, np.sin(rot)*TH, 0)
        nvx = vx + ax*DT; nvy = vy + ay*DT; sp = np.hypot(nvx, nvy)
        vm = np.where(infin, FIN.get('vmax', 900.0), vmax) if FIN else vmax
        sc = np.where(sp > vm, vm/np.maximum(sp, 1e-9), 1.0); nvx *= sc; nvy *= sc
        nrot = np.where(nvx*nvx+nvy*nvy > 1, np.arctan2(nvy, nvx), rot)
        vx = np.where(act, nvx, vx); vy = np.where(act, nvy, vy); rot = np.where(act, nrot, rot)
        x = np.where(act, x+vx*DT, x); y = np.where(act, y+vy*DT, y)
        wr = act & (ride >= 0)  # 이 프레임 시작에 길 위
        for j, (poly, cum) in enumerate(RL):
            m = wr & (ride == j)
            if not m.any(): continue
            rsp = np.where(m & on, np.minimum(rsp + TH*DT, vmax), rsp); rs = np.where(m, rs + rsp*DT, rs)
            px_, py_, dx_, dy_ = rail_sample(poly, cum, np.minimum(rs, cum[-1]))
            ex = m & (rs >= cum[-1]); L_ = cum[-1]
            e = poly[-1]; ed = poly[-1] - poly[-2]; ed = ed / np.hypot(*ed)
            px_ = np.where(ex, e[0] + ed[0]*(rs - L_), px_); py_ = np.where(ex, e[1] + ed[1]*(rs - L_), py_)
            dx_ = np.where(ex, ed[0], dx_); dy_ = np.where(ex, ed[1], dy_)
            x = np.where(m, px_, x); y = np.where(m, py_, y); vx = np.where(m, dx_*rsp, vx); vy = np.where(m, dy_*rsp, vy)
            rot = np.where(m, np.arctan2(dy_, dx_), rot)
            ride = np.where(ex, -1, ride); exit_f = np.where(ex, f, exit_f)
        ent = np.zeros(n, bool)
        if FIN:  # T91: 진입 판정은 접촉·능력보다 먼저(엔진 StageBase와 같다)
            ent = act & ~infin & (np.hypot(x-FIN['p'][0], y-FIN['p'][1]) < FIN['r'])
            infin |= ent; fin_f = np.where(ent, f+1, fin_f); fin_e = np.where(ent, f, fin_e)
        nact = act & ~wr & ~ent  # 접촉 오브젝트는 길 위 프레임·피날레 진입 프레임에 건너뛴다
        for r in RF:
            x, y, vx, vy, rot, hit = reflect(r, x, y, vx, vy, rot, nact); bounces += hit
            bounce_f = np.where(hit & (bounce_f < 0), f, bounce_f)
        for j, (poly, cum) in enumerate(RL):
            hit = nact & ~rused[j] & (ride < 0) & (np.hypot(x-poly[0][0], y-poly[0][1]) < GATE_R + REACH)
            if not hit.any(): continue
            rused[j] |= hit; ride = np.where(hit, j, ride); rs = np.where(hit, 0.0, rs)
            rsp = np.where(hit, np.hypot(vx, vy), rsp); board_f = np.where(hit, f, board_f)
            d0 = (poly[1] - poly[0]) / np.hypot(*(poly[1] - poly[0]))
            x = np.where(hit, poly[0][0], x); y = np.where(hit, poly[0][1], y)
            vx = np.where(hit, d0[0]*rsp, vx); vy = np.where(hit, d0[1]*rsp, vy); rot = np.where(hit, np.arctan2(d0[1], d0[0]), rot)
        for j, c in enumerate(CH):
            hit = nact & ~charged[j] & (np.hypot(x-c[0], y-c[1]) < CH_R + REACH)
            charged[j] |= hit; fuel = np.where(hit, np.minimum(fuel0, fuel + fuel0*CH_RATIO), fuel)
            charge_f = np.where(hit, f, charge_f)
        act_all = act; act = act & (ride < 0) & ~infin  # 길 위면 능력 영역·열·구름 건너뜀
        if FMAG:  # T91 피날레: 진입 뒤(진입 프레임 제외) 길 밖이면 자기장 행성·마그네타 회전만
            fm = act_all & infin & ~ent & (ride < 0)
            ft = np.zeros(n); fmt = np.zeros(n)
            for (px, py, zr, spin, is_mag) in FMAG:
                z = fm & (np.hypot(x-px, y-py) < zr)
                if is_mag: ft += np.where(z, spin, 0)
                else: fmt += np.where(z, spin, 0)
            th = (ft*MAG_TURN + fmt*MGR_TURN)*DT; tm = fm & ((ft != 0) | (fmt != 0)); c_ = np.cos(th); s_ = np.sin(th)
            nvx = vx*c_ - vy*s_; nvy = vx*s_ + vy*c_
            vx = np.where(tm, nvx, vx); vy = np.where(tm, nvy, vy)
            rot = np.where(tm & (vx*vx+vy*vy > 1), np.arctan2(vy, vx), rot)
        if AB or GEO:
            inF = np.zeros(n, bool); inH = np.zeros(n, bool); inM = np.zeros(n, bool); turn = np.zeros(n); mturn = np.zeros(n)
            inS = np.zeros(n, bool)
            for (px, py, b, ab, spin, gr, fan) in AB:
                d = np.hypot(x-px, y-py)
                if ab == 'ice': inF |= d < b + FROST_MARGIN
                elif ab == 'fire': inH |= d < b + HEAT_MARGIN
                elif ab in ('wind', 'frb', 'blue', 'giant', 'tgf'): pass  # T74·T76a·T80: 바람·돌풍·제트는 따로
                elif ab == 'magnetar':
                    z = d < b + MGR_MARGIN; inM |= z; mturn += np.where(z, spin, 0); mgr_f += act & z
                elif ab == 'sprite':
                    da = np.abs((np.arctan2(y-py, x-px) - fan + np.pi) % (2*np.pi) - np.pi)
                    inS |= (d >= b + SPRITE_MARGIN) & (d < gr) & (da <= SPRITE_HALF)
                else:
                    z = d < b + MAG_MARGIN; inM |= z; turn += np.where(z, spin, 0)
            for g in GEO:
                h = int(round(g.get('flip', 3.0)*60)); gs = np.where((f + SH + int(round(g.get('phase', 0.0)*60))) % (2*h) < h, 1, -1)
                z = np.hypot(x-g['p'][0], y-g['p'][1]) < g['r']; inM |= z; turn += np.where(z, gs, 0); geo_f += act & z
            inF &= act; frost_f += inF
            k = np.where(inF, 1 - ICE_DRAG*DT, 1.0); vx = vx*k; vy = vy*k
            inM &= act; mag_f += inM
            th = (turn*MAG_TURN + mturn*MGR_TURN)*DT; tm = act & ((turn != 0) | (mturn != 0)); c_ = np.cos(th); s_ = np.sin(th)
            nvx = vx*c_ - vy*s_; nvy = vx*s_ + vy*c_
            vx = np.where(tm, nvx, vx); vy = np.where(tm, nvy, vy)
            rot = np.where(tm & (vx*vx+vy*vy > 1), np.arctan2(vy, vx), rot)
            inS &= act; sprite_f += inS
            fuel = np.where(inS, np.minimum(fuel0, fuel + SPRITE_FUEL*DT), fuel)
        if has_fire:
            inH2 = np.zeros(n, bool)
            for (px, py, b, ab, spin, gr, fan) in AB:
                if ab == 'fire': inH2 |= np.hypot(x-px, y-py) < b + HEAT_MARGIN
            rate = np.where(inH2, HEAT_RATE*DT, np.where(inS, HEAT_RATE*SPRITE_HEAT*DT, -HEAT_COOL*DT))
            heat = np.where(act, np.clip(heat + rate, 0, 1), heat)
            peak_heat = np.maximum(peak_heat, heat)
        if CL:
            hid = np.zeros(n, bool)
            for cl in CL: hid |= np.hypot(x-cl['p'][0], y-cl['p'][1]) < cl['r']
            cloud_f += act & hid
        act = act_all
        cool = np.maximum(0, cool - 1)
        for j, w in enumerate(W):
            hit = act & (pend == j); q = W[w['partner']]['p']
            x = np.where(hit, q[0]+w['off'][0], x); y = np.where(hit, q[1]+w['off'][1], y); pend[hit] = -1
        peak = np.where(act, np.maximum(peak, np.hypot(vx, vy)), peak)
        if star is not None: got |= act & ~infin & (np.hypot(x-star[0], y-star[1]) < 16+REACH)
        checks = [(8, act & (heat >= 1.0))] + [(10, _seg_dist(x, y, rot, s_['p'][0], s_['p'][1]) < corona_r(s_, f)) for s_ in SU] \
            + [(c, _seg_dist(x, y, rot, px, py) < b*HB + HULL_R) for (px, py, b, r, s, md, c, m) in BB if c != 10]
        for (ab, px, py, b, gr, cd, sd, sh_) in JET:
            if ab == 'giant':
                rx = x - px; ry = y - py; al = rx*cd + ry*sd; sd_ = -rx*sd + ry*cd
                on_ = (f + sh_) % JET_PERIOD < GIANT_ON
                checks.append((11, on_ & (al >= b) & (al < gr) & (np.abs(sd_) < JET_HALF_W)))
        for (px, py, b, gr, sh_) in MGR:
            k = (f + sh_ + SH) % SGR_PERIOD; R1 = b + k*SGR_STEP
            s1 = np.hypot(x-px, y-py) - R1
            hit = np.abs(s1) <= SGR_HALF_W
            hit |= (k >= 1) & ((np.hypot(prx-px, pry-py) - (R1 - SGR_STEP))*s1 < 0)
            checks.append((14, hit & (R1 < gr)))
        for pu in PU:
            checks.append((7, _seg_dist(x, y, rot, pu['p'][0], pu['p'][1]) < PULSAR[0]*HB + HULL_R))
        for a in lay.get('ast', []):
            axy = ast_xy(a, f); checks.append((6, _seg_dist(x, y, rot, axy[0], axy[1]) < AST_R + HULL_R))
        for s_ in ST:
            sxy = storm_xy(s_, f); checks.append((9, _seg_dist(x, y, rot, sxy[0], sxy[1]) < s_['r']*HB + HULL_R))
        if FIN:
            act = act & ~infin  # 진입한 원소는 아래 실패 검사를 건너뛴다(엔진: 피날레 판정이 위험·맵 밖보다 먼저)
        elif goal is not None: checks.append((1, np.hypot(x-goal[0], y-goal[1]) < lay.get('GR', 26+REACH)))  # T86: GR = 피날레 진입 radius
        mg = lay.get('margin', 160)  # StageBase.bounds_margin (T28 Stage 15 = 10)
        checks.append((4, ~((x >= wb[0]-mg) & (x <= wb[0]+wb[2]+mg) & (y >= wb[1]-mg) & (y <= wb[1]+wb[3]+mg))))
        if prev_ov is None: prev_ov = [np.zeros(n, bool) for _ in checks]
        any_ov = np.zeros(n, bool)
        for i, (code, c) in enumerate(checks):
            if code in SHIELD_CODES:
                ent = act & c & ~prev_ov[i] & (res == 0)
                brk = ent & (sh == 0)
                sh = np.where(brk, 1, sh); last_in = np.where(brk, f, last_in); shield_f = np.where(brk, f, shield_f)
                inv = (sh == 1) & (f - last_in <= SHIELD_GRACE)
                hit = np.where(sh == 2, act & c & (res == 0), ent & ~inv)
                prev_ov[i] = c; any_ov |= c
            else:
                hit = act & c & (res == 0)
            res[hit] = code; fr[hit] = f+1
        last_in = np.where((sh == 1) & any_ov, f, last_in)
        if FIN:
            fa = (res == 0) & infin & (f > fin_e)
            arr = fa & (np.hypot(x-FIN['G'][0], y-FIN['G'][1]) <= FIN_REACH)
            lost = fa & ~arr & ~((x >= wb[0]-mg) & (x <= wb[0]+wb[2]+mg) & (y >= wb[1]-mg) & (y <= wb[1]+wb[3]+mg))
            tout = fa & ~arr & ~lost & (f - fin_e >= FIN.get('maxf', 600))
            for code, m_ in ((1, arr), (12, lost), (13, tout)):
                res[m_] = code; fr[m_] = fin_f[m_]; fin_age = np.where(m_, f - fin_e, fin_age)
        act = res == 0
        for j, w in enumerate(W):
            hit = act & (pend < 0) & (cool[j] <= 0) & (np.hypot(x-w['p'][0], y-w['p'][1]) < WH_R+REACH)
            cool[w['partner']] = np.where(hit, 78, cool[w['partner']]); warped += hit
            if lag: pend[hit] = j
            else:
                q = W[w['partner']]['p']
                x = np.where(hit, q[0]+w['off'][0], x); y = np.where(hit, q[1]+w['off'][1], y)
        if trace: tr.append((x.copy(), y.copy(), vx.copy(), vy.copy(), fuel.copy()))
    return dict(res=res, fr=fr, used=1-fuel/fuel0, fuel=fuel, got=got, peak=peak, tr=tr, warped=warped,
                bounces=bounces, charge_f=charge_f, bounce_f=bounce_f, heat=heat, peak_heat=peak_heat, frost_f=frost_f,
                mag_f=mag_f, cloud_f=cloud_f, shield_f=shield_f, sprite_f=sprite_f, board_f=board_f, exit_f=exit_f, geo_f=geo_f, wind_f=wind_f, frb_n=frb_n, frb_f=frb_f, jet_f=jet_f, lock_f=lock_f, mgr_f=mgr_f, fin_f=fin_f, fin_age=fin_age)
