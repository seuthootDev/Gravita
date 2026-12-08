# T42 단원 4: planets 항목 ab='mag'(+ spin=1 시계 / -1 반시계, 화면 y 아래 기준) = 영역(몸체 + MAG_MARGIN) 안이면
#  속도를 (영역 spin 합)*MAG_TURN*DT 라디안 회전(속력 그대로) + rot = 속도 방향. clouds=[dict(p=(x,y), r=반경)] = 물리 없음,
#  중심 거리 < r인 프레임을 cloud_f로 센다(엔진 StageBase.cloud_frames). ability_on=False면 둘 다 꺼진다.
#  능력 순서: 서리 → 자기장 → 열 → 구름 (엔진 StageBase._apply_abilities와 같음). mag_f = 자기장 영역 안 프레임.
# T30 단원 3 시뮬 = sim11 + 능력 행성(엔진 AbilityPlanet.gd + StageBase._apply_abilities와 같은 식).
#  planets 항목에 ab='ice'|'fire' (중력·충돌은 그대로 등급 행성). ability_on=False면 능력만 끈다.
#  얼음: 우주선 중심이 (몸체 + FROST_MARGIN) 안인 얼음 행성이 하나라도 있으면 v *= 1 - ICE_DRAG*DT (프레임당 한 번).
#  화염: (몸체 + HEAT_MARGIN) 안이면 heat += HEAT_RATE*DT, 아니면 -= HEAT_COOL*DT, [0,1]. heat >= 1 → 결과 8(HEAT).
#  순서: ... 정거장들 → 능력(드래그·열) → 별·[HEAT]·위험·Goal·맵 밖. HEAT 엔진 frames = 시뮬 fr - 1 (MAP_OUT과 같음).
# T23 단원 2 시뮬 = sim10 + 펄서·반사판·충전 정거장 (엔진 Pulsar.gd / Reflector.gd / ChargeStation.gd와 같은 식).
#  pulsar  = [dict(p=(x,y), on=초, off=초, phase=초)]  켜짐: (f + round(phase*60)) % (on_f+off_f) < on_f. 꺼지면 가속 0, 코어 충돌(18×0.85)은 늘.
#  refl    = [dict(p=(x,y), ang=라디안, len=px)]        선체 축 선분 vs 판 선분 거리 < 5+4 이고 v·n<0 이면 반사 ×0.9, 밀어내기, 회전=속도.
#  charger = [(x,y)]                                    중심 거리 < 20+18 이면 연료 += 지급량×0.3(상한), 한 번.
# 엔진 순서: 중력(펄서 on(f)) → 추진 → 속도·회전·위치 → [반사판들 → 정거장들](StageBase ship_contact) → 별·위험·Goal·맵 밖.
# 결과 코드: 1 WIN, 2 행성, 4 맵 밖, 5 블랙홀, 6 소행성, 7 펄서, 8 HEAT.
import numpy as np
from sim9 import PLANET, DT, TH, REACH, HULL_R, HULL_HALF, HULL_OFF, HB, AST_R, _g, _seg_dist, ast_xy, bodies
from sim10 import WH_R
PULSAR = (18, 260, 9.0e6, 60)
FROST_MARGIN = 60.0; ICE_DRAG = 0.6; HEAT_MARGIN = 80.0; HEAT_RATE = 0.6; HEAT_COOL = 0.3
MAG_MARGIN = 90.0; MAG_TURN = 1.2
REF_HALF = 4.0; REF_DAMP = 0.9; CH_R = 20.0; CH_RATIO = 0.3


def pulsar_on(pu, f):
    on = int(round(pu['on']*60)); per = on + int(round(pu['off']*60))
    return per <= 0 or ((f + int(round(pu.get('phase', 0.0)*60))) % per) < on


def _closest(px, py, ax, ay, bx, by):
    abx = bx-ax; aby = by-ay
    t = np.clip(((px-ax)*abx + (py-ay)*aby) / max(abx*abx+aby*aby, 1e-9), 0, 1)
    return ax+abx*t, ay+aby*t


def _closest_v(qx, qy, ax, ay, bx, by):  # 점 q(스칼라) → 선분 a-b(배열)
    abx = bx-ax; aby = by-ay
    t = np.clip(((qx-ax)*abx + (qy-ay)*aby) / np.maximum(abx*abx+aby*aby, 1e-9), 0, 1)
    return ax+abx*t, ay+aby*t


def reflect(r, x, y, vx, vy, rot, act):
    cx = np.cos(rot); cy = np.sin(rot); ox = x + cx*HULL_OFF; oy = y + cy*HULL_OFF
    h0x = ox - cx*HULL_HALF; h0y = oy - cy*HULL_HALF; h1x = ox + cx*HULL_HALF; h1y = oy + cy*HULL_HALF
    ux = np.cos(r['ang'])*r['len']/2; uy = np.sin(r['ang'])*r['len']/2
    q0 = (r['p'][0]-ux, r['p'][1]-uy); q1 = (r['p'][0]+ux, r['p'][1]+uy)
    cands = []
    for hx, hy in ((h0x, h0y), (h1x, h1y)):
        px, py = _closest(hx, hy, q0[0], q0[1], q1[0], q1[1]); cands.append((hx, hy, px, py))
    for q in (q0, q1):
        hx, hy = _closest_v(q[0], q[1], h0x, h0y, h1x, h1y); cands.append((hx, hy, np.full_like(x, q[0]), np.full_like(x, q[1])))
    bd = np.full_like(x, np.inf); bh = [None]*4
    sel = np.zeros((4,)+x.shape, bool)
    ds = [np.hypot(c[0]-c[2], c[1]-c[3]) for c in cands]
    for i, d in enumerate(ds):  # 엔진과 같이 앞선 후보 우선(엄격한 <)
        better = d < bd; bd = np.where(better, d, bd)
        for j in range(i): sel[j] &= ~better
        sel[i] = better
    hx = sum(np.where(sel[i], cands[i][0], 0) for i in range(4)); hy = sum(np.where(sel[i], cands[i][1], 0) for i in range(4))
    px = sum(np.where(sel[i], cands[i][2], 0) for i in range(4)); py = sum(np.where(sel[i], cands[i][3], 0) for i in range(4))
    contact = HULL_R + REF_HALF
    nx = (hx-px)/np.maximum(bd, 1e-9); ny = (hy-py)/np.maximum(bd, 1e-9)
    vn = vx*nx + vy*ny
    hit = act & (bd < contact) & (bd > 1e-6) & (vn < 0)
    nvx = (vx - 2*vn*nx)*REF_DAMP; nvy = (vy - 2*vn*ny)*REF_DAMP
    vx = np.where(hit, nvx, vx); vy = np.where(hit, nvy, vy)
    x = np.where(hit, x + nx*(contact-bd), x); y = np.where(hit, y + ny*(contact-bd), y)
    rot = np.where(hit & (vx*vx+vy*vy > 1), np.arctan2(vy, vx), rot)
    return x, y, vx, vy, rot, hit


def run(lay, A, B, L=0, A2=None, B2=None, grav=True, maxf=2400, trace=False, lag=0, worm_on=True,
        pulsar_on_flag=True, refl_on=True, charger_on=True, ability_on=True):
    A = np.atleast_1d(np.asarray(A)); B = np.atleast_1d(np.asarray(B)); n = len(A)
    if A2 is None: A2 = np.zeros(n, int); B2 = np.zeros(n, int)
    vmax = lay.get('vmax', 410.0); BB = bodies(lay); goal = lay.get('G'); star = lay.get('star')
    W = lay.get('worm', []) if worm_on else []
    PU = lay.get('pulsar', []); RF = lay.get('refl', []) if refl_on else []
    CH = lay.get('charger', []) if charger_on else []
    wb = lay.get('wb', (0, 0, 1152, 648)); fuel0 = float(lay['fuel'])
    x = np.full(n, float(lay['ship'][0])); y = np.full(n, float(lay['ship'][1]))
    vx = np.zeros(n); vy = np.zeros(n); rot = np.full(n, np.arctan2(lay['v0'][1], lay['v0'][0]))
    fuel = np.full(n, fuel0); res = np.zeros(n, int); fr = np.zeros(n, int)
    got = np.zeros(n, bool); peak = np.zeros(n); launched = False; tr = []
    cool = np.zeros((len(W), n), int); pend = np.full(n, -1); warped = np.zeros(n, int)
    charged = np.zeros((len(CH), n), bool); bounces = np.zeros(n, int); charge_f = np.full(n, -1); bounce_f = np.full(n, -1)
    AB = [(p['p'][0], p['p'][1], PLANET[p['cls']][0], p['ab'], p.get('spin', 1)) for p in lay.get('planets', []) if p.get('ab')] if ability_on else []
    CL = lay.get('clouds', []) if ability_on else []
    heat = np.zeros(n); peak_heat = np.zeros(n); frost_f = np.zeros(n, int); mag_f = np.zeros(n, int); cloud_f = np.zeros(n, int)
    for f in range(maxf):
        act = res == 0
        if not act.any(): break
        if f < L: continue
        if not launched:
            vx[:] = lay['v0'][0]; vy[:] = lay['v0'][1]; launched = True
        ax = np.zeros(n); ay = np.zeros(n)
        if grav:
            for (px, py, b, r, s, md, c) in BB:
                gx, gy = _g(px, py, x, y, s, r, md); ax += gx; ay += gy
            for pu in PU:
                if pulsar_on_flag and pulsar_on(pu, f):
                    gx, gy = _g(pu['p'][0], pu['p'][1], x, y, PULSAR[2], PULSAR[1], PULSAR[3]); ax += gx; ay += gy
        on = act & (((f >= A) & (f < B)) | ((f >= A2) & (f < B2))) & (fuel > 0)
        fuel = np.where(on, np.maximum(0, fuel - DT), fuel)
        ax = ax + np.where(on, np.cos(rot)*TH, 0); ay = ay + np.where(on, np.sin(rot)*TH, 0)
        nvx = vx + ax*DT; nvy = vy + ay*DT; sp = np.hypot(nvx, nvy)
        sc = np.where(sp > vmax, vmax/np.maximum(sp, 1e-9), 1.0); nvx *= sc; nvy *= sc
        nrot = np.where(nvx*nvx+nvy*nvy > 1, np.arctan2(nvy, nvx), rot)
        vx = np.where(act, nvx, vx); vy = np.where(act, nvy, vy); rot = np.where(act, nrot, rot)
        x = np.where(act, x+vx*DT, x); y = np.where(act, y+vy*DT, y)
        for r in RF:
            x, y, vx, vy, rot, hit = reflect(r, x, y, vx, vy, rot, act); bounces += hit
            bounce_f = np.where(hit & (bounce_f < 0), f, bounce_f)
        for j, c in enumerate(CH):
            hit = act & ~charged[j] & (np.hypot(x-c[0], y-c[1]) < CH_R + REACH)
            charged[j] |= hit; fuel = np.where(hit, np.minimum(fuel0, fuel + fuel0*CH_RATIO), fuel)
            charge_f = np.where(hit, f, charge_f)
        if AB:
            inF = np.zeros(n, bool); inH = np.zeros(n, bool); inM = np.zeros(n, bool); turn = np.zeros(n)
            for (px, py, b, ab, spin) in AB:
                d = np.hypot(x-px, y-py)
                if ab == 'ice': inF |= d < b + FROST_MARGIN
                elif ab == 'fire': inH |= d < b + HEAT_MARGIN
                else:
                    z = d < b + MAG_MARGIN; inM |= z; turn += np.where(z, spin, 0)
            inF &= act; frost_f += inF
            k = np.where(inF, 1 - ICE_DRAG*DT, 1.0); vx = vx*k; vy = vy*k
            inM &= act; mag_f += inM
            th = turn*MAG_TURN*DT; tm = act & (turn != 0); c_ = np.cos(th); s_ = np.sin(th)
            nvx = vx*c_ - vy*s_; nvy = vx*s_ + vy*c_
            vx = np.where(tm, nvx, vx); vy = np.where(tm, nvy, vy)
            rot = np.where(tm & (vx*vx+vy*vy > 1), np.arctan2(vy, vx), rot)
            if any(a[3] == 'fire' for a in AB):
                heat = np.where(act, np.clip(heat + np.where(inH, HEAT_RATE*DT, -HEAT_COOL*DT), 0, 1), heat)
                peak_heat = np.maximum(peak_heat, heat)
        if CL:
            hid = np.zeros(n, bool)
            for cl in CL: hid |= np.hypot(x-cl['p'][0], y-cl['p'][1]) < cl['r']
            cloud_f += act & hid
        cool = np.maximum(0, cool - 1)
        for j, w in enumerate(W):
            hit = act & (pend == j); q = W[w['partner']]['p']
            x = np.where(hit, q[0]+w['off'][0], x); y = np.where(hit, q[1]+w['off'][1], y); pend[hit] = -1
        peak = np.where(act, np.maximum(peak, np.hypot(vx, vy)), peak)
        if star is not None: got |= act & (np.hypot(x-star[0], y-star[1]) < 16+REACH)
        checks = [(8, act & (heat >= 1.0))] + [(c, _seg_dist(x, y, rot, px, py) < b*HB + HULL_R) for (px, py, b, r, s, md, c) in BB]
        for pu in PU:
            checks.append((7, _seg_dist(x, y, rot, pu['p'][0], pu['p'][1]) < PULSAR[0]*HB + HULL_R))
        for a in lay.get('ast', []):
            axy = ast_xy(a, f); checks.append((6, _seg_dist(x, y, rot, axy[0], axy[1]) < AST_R + HULL_R))
        if goal is not None: checks.append((1, np.hypot(x-goal[0], y-goal[1]) < 26+REACH))
        mg = lay.get('margin', 160)  # StageBase.bounds_margin (T28 Stage 15 = 10)
        checks.append((4, ~((x >= wb[0]-mg) & (x <= wb[0]+wb[2]+mg) & (y >= wb[1]-mg) & (y <= wb[1]+wb[3]+mg))))
        for code, c in checks:
            hit = act & c & (res == 0); res[hit] = code; fr[hit] = f+1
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
                bounces=bounces, charge_f=charge_f, bounce_f=bounce_f, heat=heat, peak_heat=peak_heat, frost_f=frost_f, mag_f=mag_f, cloud_f=cloud_f)
