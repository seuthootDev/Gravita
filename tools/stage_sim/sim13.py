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
SHIELD_CODES = (2, 6, 7)


def run(lay, A, B, L=0, A2=None, B2=None, grav=True, maxf=2400, trace=False, lag=0, worm_on=True,
        pulsar_on_flag=True, refl_on=True, charger_on=True, ability_on=True, ship_items=()):
    A = np.atleast_1d(np.asarray(A)); B = np.atleast_1d(np.asarray(B)); n = len(A)
    if A2 is None: A2 = np.zeros(n, int); B2 = np.zeros(n, int)
    ship_items = set(ship_items) | set(lay.get('ship_items', ()))
    vmax = lay.get('vmax', 410.0); goal = lay.get('G'); star = lay.get('star')
    BB = []  # (x, y, body, radius, strength, min_dist, code, mult)
    for p in lay.get('planets', []):
        b, r, s, md = PLANET[p['cls']]; BB.append((p['p'][0], p['p'][1], b, r, s, md, 2, MULT[p.get('item')]))
    bh_item = lay.get('bh_item', [])
    for i, h in enumerate(lay.get('bh', [])):
        b, r, s, md = BH; BB.append((h[0], h[1], b, r, s, md, 5, MULT[bh_item[i] if i < len(bh_item) else None]))
    W = lay.get('worm', []) if worm_on else []
    PU = lay.get('pulsar', []); RF = lay.get('refl', []) if refl_on else []
    CH = lay.get('charger', []) if charger_on else []
    wb = lay.get('wb', (0, 0, 1152, 648))
    fuel0 = float(lay['fuel']) * (FUEL_BOOST if 'fuel_boost' in ship_items else 1.0)
    x = np.full(n, float(lay['ship'][0])); y = np.full(n, float(lay['ship'][1]))
    vx = np.zeros(n); vy = np.zeros(n); rot = np.full(n, np.arctan2(lay['v0'][1], lay['v0'][0]))
    fuel = np.full(n, fuel0); res = np.zeros(n, int); fr = np.zeros(n, int)
    got = np.zeros(n, bool); peak = np.zeros(n); launched = False; tr = []
    cool = np.zeros((len(W), n), int); pend = np.full(n, -1); warped = np.zeros(n, int)
    charged = np.zeros((len(CH), n), bool); bounces = np.zeros(n, int); charge_f = np.full(n, -1); bounce_f = np.full(n, -1)
    AB = [(p['p'][0], p['p'][1], PLANET[p['cls']][0], p['ab'], p.get('spin', 1)) for p in lay.get('planets', [])
          if p.get('ab') and p.get('item') != 'ability_off'] if ability_on else []
    CL = [c for c in lay.get('clouds', []) if c.get('item') != 'ability_off'] if ability_on else []
    has_fire = any(p.get('ab') == 'fire' and p.get('item') != 'ability_off' for p in lay.get('planets', [])) and ability_on
    heat = np.zeros(n); peak_heat = np.zeros(n); frost_f = np.zeros(n, int); mag_f = np.zeros(n, int); cloud_f = np.zeros(n, int)
    shield = 'shield' in ship_items
    sh = np.zeros(n, int) if shield else np.full(n, 2)  # 0 준비, 1 깨짐(통과 중), 2 없음
    last_in = np.full(n, -10**9); shield_f = np.full(n, -1); prev_ov = None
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
        if has_fire:
            inH2 = np.zeros(n, bool)
            for (px, py, b, ab, spin) in AB:
                if ab == 'fire': inH2 |= np.hypot(x-px, y-py) < b + HEAT_MARGIN
            heat = np.where(act, np.clip(heat + np.where(inH2, HEAT_RATE*DT, -HEAT_COOL*DT), 0, 1), heat)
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
        checks = [(8, act & (heat >= 1.0))] + [(c, _seg_dist(x, y, rot, px, py) < b*HB + HULL_R) for (px, py, b, r, s, md, c, m) in BB]
        for pu in PU:
            checks.append((7, _seg_dist(x, y, rot, pu['p'][0], pu['p'][1]) < PULSAR[0]*HB + HULL_R))
        for a in lay.get('ast', []):
            axy = ast_xy(a, f); checks.append((6, _seg_dist(x, y, rot, axy[0], axy[1]) < AST_R + HULL_R))
        if goal is not None: checks.append((1, np.hypot(x-goal[0], y-goal[1]) < 26+REACH))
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
                mag_f=mag_f, cloud_f=cloud_f, shield_f=shield_f)
