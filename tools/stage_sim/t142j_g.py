# T142j Stage 120 퍼즐 생성기(피날레 앞까지, 2160×756): 출발 뒤 반복 FRB 파면(겹 박자) → 자이언트 제트 빔(240f 중 90f 켜짐)
#  → 밀기 1 [L+a1, +N1) → 캐링턴(가장자리 현) → 밀기 2 [B1+g, +N2)(상한) → 초대질량 원반 틈 → 허리케인 고리 → 짧게 웜홀 입구(= 임시 Goal).
#  119 교훈: 초대질량을 고리 앞에, 고리 뒤는 짧게(입구 반경 40이 계단 각을 흡수). 피날레 = t142j_fin(도착 때 τ 띠 → 원반 틈이 묶음).
#  평가 = t142i_g 격자(PER 720 = lcm(제트 240, FRB 180, 원반 360)). 출력에 입구 도착 프레임 mod 360 퍼짐(arr) — 피날레 τ 띠(~100f)에 들어야.
# python t142j_g.py <seed> <secs> → t142j_g_<seed>.json  (sim37, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, math, numpy as np
import sim37, t142i_g as g
g.W_ = 2160; g.PER = 720
from t142i_g import U, inside, rd, side, tr, perp_pt, turned, F, FAIL
PER = 720
FIN_BOX = (1300, 0, 2160, 560)  # 피날레 자리(퍼즐이 들어가면 안 됨)
def in_fin(p): return FIN_BOX[0] < p[0] < FIN_BOX[2] and FIN_BOX[1] < p[1] < FIN_BOX[3]
def objs(l):
    return [np.array(p['p']) for p in l['planets']] + [np.array(x['p']) for x in l['geo']] + [np.array(x['p']) for x in l['storm']] \
        + [np.array(x['p']) for x in l['smbh']]
def far(l, p, d): return all(np.hypot(*(p - o)) >= d for o in objs(l))
def surv(q, L, k=300): return (q['res'] == 0) | ((q['res'] == 4) & (q['fr'] - L >= k))
def prefix(r):
    v = U(r, 120, 170); y0 = U(r, 250, 600); va = np.radians(U(r, -12, 12))
    l = dict(ship=(float(os.environ.get("SX", 230)), round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, 2160, 756),
             fuel=round(U(r, 0.8, 1.1), 2), margin=160.0, vmax=float(round(v + U(r, float(os.environ.get('VA', 60)), float(os.environ.get('VB', 140))))),
             planets=[], geo=[], storm=[], smbh=[], turret=[], clouds=[], worm=[])
    # [1a] 반복 FRB(S/M): 출발 자리 뒤 90~150, 파면이 등을 밂(L마다 몇 겹 실리는지 다름)
    a = math.radians(180 + U(r, -60, 60)); d = U(r, 95, 150); cls = int(r.integers(0, 2))
    pf = np.array(l['ship']) + np.array([math.cos(a), math.sin(a)])*(d + 10*cls)
    if not (20 < pf[0] and 40 < pf[1] < 716): F('1a'); return None
    l['planets'].append(dict(p=rd(pf), cls=cls, ab='frb', strong=True, phase=round(U(r, 0, 3), 2)))
    _, xy = tr(l, 0, maxf=500)
    if len(xy) < 150: F('1b'); return None
    # [1b] 자이언트 제트(S): 길 x 280~600 점 옆 110~170, 빔이 길을 가로지름
    ks = [k for k in range(len(xy) - 2) if xy[k][0] - l["ship"][0] > 150 and xy[k][0] < 700 and inside(xy[k], 60)]
    if not ks: F('1c'); return None
    k = ks[r.integers(len(ks))]; pj, _ = perp_pt(xy, k, side(r)*U(r, 110, 170))
    if not inside(pj, 30): F('1d'); return None
    to = xy[k] - pj; dj = math.degrees(math.atan2(to[1], to[0])) + U(r, -10, 10)
    l['planets'].append(dict(p=rd(pj), cls=0, ab='giant', dir=round(dj, 1), phase=round(U(r, 0, 4), 2)))
    # 출발 창: L(6f)마다 아무 밀기 1로 빔을 지나 300f 살아남는 비율
    tk = int(l['fuel']*60); Ls = np.arange(0, PER, 6); A = r.integers(0, 110, 24); N = r.integers(10, tk, 24); okL = []; cand = []
    for L in Ls:
        q = sim37.run(l, L + A, L + A + N, L=int(L), maxf=int(L) + 420); s_ = surv(q, L, 400)
        okL.append(s_.any()); cand += [(int(L), int(A[j]), int(N[j])) for j in np.where(s_)[0]]
    w = float(np.mean(okL))
    if not 0.15 <= w <= float(os.environ.get('W1MAX', 0.6)): F('1w%d' % int(w*10)); return None
    L0, a1, N1 = cand[r.integers(len(cand))]
    q, xy = tr(l, L0, L0 + a1, N1, maxf=1100); n = len(xy) - 2
    if q['jet_f'][0] != 0 and False: pass
    # [2] 캐링턴: 밀기 1 뒤 길 x 600~1100 옆 가장자리 현, flip 2.0초(반주기 60f, 주기 120 | 720)
    ks = [k for k in range(a1 + N1, n) if 600 < xy[k][0] < 1150 and inside(xy[k], 110) and far(l, xy[k], 200)]
    if not ks: F(2); return None
    rc = U(r, 80, 100); pc, _ = perp_pt(xy, ks[r.integers(len(ks))], side(r)*rc*U(r, 0.55, 0.85))
    l['geo'].append(dict(p=rd(pc), r=round(rc, 1), flip=float(os.environ.get('CFLIP', 2.0)), phase=round(U(r, 0, 2), 2), strong=True))
    q, xy = tr(l, L0, L0 + a1, N1, maxf=1100); n = len(xy) - 2
    inC = np.where(np.hypot(*(xy - pc).T) < rc)[0]
    if not len(inC) or q['res'][0] not in (0, 4) or n < inC.max() + 150: F('2b'); return None
    return (l, L0, a1, N1, tk, xy, n, int(inC.max()))
def complete(r, pre):
    l, L0, a1, N1, tk, xy, n, kc = pre; l = copy.deepcopy(l)
    if tk - N1 < 6: F(3); return None
    # [3] 밀기 2: 캐링턴 뒤 5~60f
    for _ in range(8):
        ga = int(U(r, 5, 60)); N2 = int(min(tk - N1, U(r, 6, 30))); A2 = L0 + kc + ga
        q, xy2 = tr(l, L0, L0 + a1, N1, A2, N2, maxf=1300)
        if q['res'][0] in (0, 4) and len(xy2) - 2 >= kc + ga + N2 + 200: xy = xy2; n = len(xy) - 2; break
    else: F(3); return None
    k2 = kc + ga + N2
    # [4] 초대질량: 밀기 2 뒤 길 옆 110~300, 원반(180) 지날 때 틈이 오게 위상 맞춤
    ks2 = [k for k in range(k2 + 5, min(n, k2 + 200)) if inside(xy[k], 70) and not in_fin(xy[k])]
    if not ks2: F(4); return None
    found = False
    for k in r.choice(ks2, min(4, len(ks2)), replace=False):
        for sd2 in (1, -1):
            for off in np.arange(float(os.environ.get('SMO0', 230)), float(os.environ.get('SMO1', 380)), 8):
                p, _ = perp_pt(xy, int(k), sd2*off)
                if not inside(p, 60) or in_fin(p) or not far(l, p, 250): continue
                l2 = copy.deepcopy(l); l2['smbh'].append(dict(p=rd(p), phase=round(U(r, 0, 360), 1)))
                for _it in range(4):
                    q2, xy2 = tr(l2, L0, L0 + a1, N1, A2, N2, maxf=1300)
                    if q2['res'][0] != 19: break
                    fd = L0 + len(xy2) - 1; th = math.degrees(math.atan2(xy2[-1][1] - p[1], xy2[-1][0] - p[0]))
                    l2['smbh'][0]['phase'] = round((th - fd) % 360, 1)
                if q2['res'][0] not in (0, 4) or len(xy2) - 2 < int(k) + 120: F('4r%d' % q2['res'][0]); continue
                dd = np.hypot(*(xy2 - p).T)
                if dd.min() > DISK_IN or (dd < sim37.DISK_RADIUS + 8).sum() == 0: F('4far'); continue  # 원반 고리를 지나야
                if float(np.hypot(*(xy2[:k2] - xy[:k2]).T).max()) > 8: F('4chg'); continue
                if tr(l2, L0, L0 + a1, N1, maxf=1300)[0]['res'][0] in (0, 1, 4): F('4p2'); continue  # 밀기 2 없으면 붙잡혀야
                l = l2; xy = xy2; n = len(xy) - 2; ps = p; found = True; break
            if found: break
        if found: break
    if not found: F('4b'); return None
    kd = int(np.where(np.hypot(*(xy - ps).T) < sim37.DISK_RADIUS + 8)[0].max())
    if os.environ.get('WIN_IN') == '1':  # 웜홀 입구를 원반 고리 안(틈을 지나야 닿음 → 도착 때 묶임)
        dd = np.hypot(*(xy - ps).T); kin = [q_ for q_ in range(len(xy) - 2) if 75 < dd[q_] < 160]
        if not kin: F('5in'); return None
        W = xy[kin[r.integers(len(kin))]]
        l['worm'] = [dict(p=rd(W), partner=1, off=(0.0, 0.0)), dict(p=WEXIT, partner=0, off=(0.0, 0.0))]
        l['G'] = rd(W); l['GR'] = 22.0 + sim37.REACH; l['storm'] = [dict(p=(-500.0, -500.0), r=40.0, strong=True, spin=1)]
        l['ref'] = [int(L0), int(a1), int(N1), int(A2 - (L0 + a1 + N1)), int(N2)]
        return l
    # [5] 허리케인: 원반 뒤 길 옆 70~87 → 꺾임(≥ 40°), 고리 뒤 80~200f 안에 웜홀 입구
    kk = [k for k in range(kd + 20, min(n, kd + 300)) if inside(xy[k], 100) and not in_fin(xy[k]) and far(l, xy[k], 200)]
    if not kk: F(5); return None
    for _ in range(20):
        k = kk[r.integers(len(kk))]; sd_ = side(r); ph_, _ = perp_pt(xy, k, sd_*U(r, 70, 87))
        if not far(l, ph_, 200): continue
        l2 = copy.deepcopy(l); l2['storm'].append(dict(p=rd(ph_), r=40.0, strong=True, spin=sd_))
        for spin in (sd_, -sd_):
            l2['storm'][0]['spin'] = spin
            q2, xy2 = tr(l2, L0, L0 + a1, N1, A2, N2, maxf=1300)
            inR = np.where(np.hypot(*(xy2 - ph_).T) < 88)[0]
            if q2['res'][0] in (0, 4) and len(inR) and len(xy2) - 2 > inR.max() + 90 \
                    and turned(xy2, max(inR.min() - 4, 0), inR.max() + 4) > math.radians(float(os.environ.get('RTURN', 40))): break
        else: continue
        kx = int(inR.max()); kw = [q_ for q_ in range(kx + int(os.environ.get('KW0', 40)), min(len(xy2) - 2, kx + int(os.environ.get('KW1', 160)))) if inside(xy2[q_], 60) and not in_fin(xy2[q_])
                                    and np.hypot(*(xy2[q_] - ph_)) > float(os.environ.get('KWD', 130)) and far(l2, xy2[q_], 150)]
        if not kw: continue
        W = xy2[kw[r.integers(len(kw))]]; l2['worm'] = [dict(p=rd(W), partner=1, off=(0.0, 0.0)), dict(p=WEXIT, partner=0, off=(0.0, 0.0))]
        l2['G'] = rd(W); l2['GR'] = 22.0 + sim37.REACH  # 퍼즐 평가 = 입구에 닿기(웜홀 반경)
        l2['ref'] = [int(L0), int(a1), int(N1), int(A2 - (L0 + a1 + N1)), int(N2)]
        return l2
    F(6); return None
DISK_IN = float(os.environ.get('DISKIN', 200))
WEXIT = (1900.0, 720.0)
def arrivals(l, o, good, ax):
    # 이긴 칸의 입구 도착 프레임 mod 360 퍼짐: 가장 좁은 원형 구간 길이(이긴 칸 90%가 드는)
    fr = o['fr'][good].astype(int) % 360
    if not len(fr): return 360
    h = np.bincount(fr, minlength=360); best = 360
    for w in range(10, 361, 10):
        c = np.convolve(np.concatenate([h, h[:w]]), np.ones(w, int), 'valid')[:360]
        if c.max() >= 0.9*h.sum(): return w
    return best
def evals(l, st=None):
    st = st or tuple(int(x) for x in os.environ.get('ST', '12,10,3,20,3').split(','))
    os.environ['GMIN0'] = str(max(0, l['ref'][3] - 60)); os.environ['GMAX'] = str(l['ref'][3] + 60)
    ax, o = g.lattice(l, st); W = o['res'] == 1
    if W.sum() < 30: return None
    idle = W[:, :, 0, :, 0].any()
    Wh = g.wins(g.variant(l, 'hu_off'), st) if l['storm'][0]['p'][0] > 0 else np.zeros_like(W)
    good = W & ~Wh & ~W[:, :, :1] & ~W[:, :, :, :, :1]
    s = dict(W=int(W.sum()), G=int(good.sum()), idle=bool(idle))
    if s['G'] == 0: return s
    s['Lw'] = round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3); s['LwA'] = round(float(W.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['d'] = round(g.depth(good, st), 1); s['arr'] = arrivals(l, o, good, ax)
    lj = copy.deepcopy(l); [p.update(item='ability_off') for p in lj['planets'] if p.get('ab') == 'giant']
    s['jet_off'] = round(float((g.wins(lj, st)).any(axis=(1, 2, 3, 4)).mean()), 3)
    s['score'] = round(s['d']**2/36*np.log1p(s['G'])*min(1.0, s['Lw']/0.15)*max(0.05, 1 - 5*max(0, s['LwA'] - 0.4))
                       * (0.0 if idle else 1.0)*(1.0 if os.environ.get('NOARR') == '1' else min(1.0, 120/max(s['arr'], 1)))*max(0.1, min(1.0, (s['jet_off'] - s['LwA'])/0.1)), 3)
    return s
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0); pre = None
    while time.time() - t0 < secs:
        st['tries'] += 1
        if st['tries'] % int(os.environ.get('REUSE', 4)) == 1 or pre is None: pre = prefix(r)
        if pre is None: continue
        l = complete(r, pre)
        if not l: continue
        st['gen'] += 1
        if os.environ.get('NOEV') == '1': best.append(({}, l)); json.dump(best[-20:], open(f't142j_g_{seed}.json', 'w'), default=float); continue
        t1 = time.time(); s = evals(l); print(s, round(time.time() - t1, 1), flush=True)
        if s and s.get('score', 0) > 0:
            best.append((s, l)); best.sort(key=lambda o_: -o_[0]['score']); json.dump(best[:15], open(f't142j_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
