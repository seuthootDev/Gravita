# T142i Stage 119 생성기 2판(첫 바퀴 t142i_g 재설계): 출발 길에 캐링턴(두 번 뒤집힘, L이 고리 드는 자리·방향을 정함 = 판단 ①)
#  → 밀기 1 [L+a1, +N1)(속력 = 허리케인 바깥 고리에서 꺾이는 각 = 판단 ②) → 블루 제트 빔 가속 → 밀기 2 [B1+g, +N2)(짧은 틈 축,
#  초대질량 고리 틈 = 판단 ④) → 떠다니는 암흑 성운 속 Goal. 급유선 = 별 길(연료 판단 뺌, 111·117로 2칸). 평가·격자 = t142i_g.
# 속도 상한 vmax ≈ 고리 반 바퀴 속력(205~235): 고리 꺾임각은 속력이 정함(옆 8~10px 띠에서 거의 같음) → 상한에 닿는 밀기 1은 모두 같은 각(N1 띠 넓음).
# python t142i_h.py <seed> <secs> → t142i_h_<seed>.json  (sim37, NUMBA_NUM_THREADS=12, GMAX=240 기본)
import sys, os, json, time, copy, math, numpy as np
os.environ.setdefault('GMAX', '240')
import sim37, t142i_g as g
from t142i_g import U, inside, rd, side, tr, perp_pt, turned, far, lattice, variant, goodmask, idle_any, PER, nmax, F, FAIL
CFLIP = float(os.environ.get('CFLIP', 3.0))
def gax(g0, w=int(os.environ.get('GW', 120))):  # 밀기 2 틈 축 = 설계 틈 ± w(고리 뒤에 묶음)
    os.environ['GMIN0'] = str(max(0, int(g0) - w)); os.environ['GMAX'] = str(int(g0) + w)
def ring_ok(l, L, a1, N1, ph_):
    q2, xy2 = tr(l, L, L + a1, N1, maxf=900); inR = np.where(np.hypot(*(xy2 - ph_).T) < 88)[0]
    return q2, xy2, inR, (q2['res'][0] in (0, 4) and len(inR) > 0 and len(xy2) - 2 > inR.max() + int(os.environ.get('RCONT', 180))
                          and turned(xy2, max(inR.min() - 4, 0), inR.max() + 4) > math.radians(float(os.environ.get('RTURN', 115))))
def prefix(r):
    v = U(r, float(os.environ.get('V0A', 105)), float(os.environ.get('V0B', 150))); y0 = U(r, float(os.environ.get('Y0A', 560)), float(os.environ.get('Y0B', 660))); va = np.radians(U(r, -5, 4))
    l = dict(ship=(90.0, round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, 1600, 756),
             fuel=round(U(r, 0.75, 1.0), 2), margin=160.0, vmax=float(round(v + U(r, float(os.environ.get('VA', 30)), float(os.environ.get('VB', 80))))),
             planets=[], geo=[], storm=[], smbh=[], turret=[], clouds=[])
    q, xy = tr(l, 0, maxf=400)
    # [1] 캐링턴: 출발 길 x 280~520 위(옆 ±30), r 80~100 — 반주기 45f, L마다 꺾이는 쪽이 바뀜
    ks = [k for k in range(len(xy) - 2) if 280 < xy[k][0] < 520 and inside(xy[k], 100)]
    if not ks: F(1); return None
    rc = U(r, 80, 100); pc, _ = perp_pt(xy, ks[r.integers(len(ks))], side(r)*rc*U(r, float(os.environ.get('CRA', 0.55)), float(os.environ.get('CRB', 0.85))))  # 가장자리 짧은 현(반주기보다 짧게 지남 → L 띠)
    l['geo'].append(dict(p=rd(pc), r=round(rc, 1), flip=CFLIP, phase=round(U(r, 0, CFLIP), 2), strong=True))
    tk = int(l['fuel']*60); cand = []
    for L in r.integers(0, PER, 6):
        A = r.integers(0, 110, 10); N = r.integers(18, tk - 6, 10)
        q = sim37.run(l, L + A, L + A + N, L=int(L), maxf=int(L) + 500)
        cand += [(int(L), int(A[j]), int(N[j])) for j in range(10) if q['res'][j] == 0 or (q['res'][j] == 4 and q['fr'][j] - L >= 300)]
    if not cand: F(2); return None
    L0, a1, N1 = cand[r.integers(len(cand))]
    # L0 = 캐링턴 꺾임이 같은 가장 긴 L 띠의 가운데(섞인 경계 = 바늘 피함). 위치 비교 = 출발 뒤 300f
    pos = []
    for L in range(0, PER, 3):
        _, xq = tr(l, L, L + a1, N1, maxf=301); pos.append(xq[min(300, len(xq) - 1)])
    pos = np.array(pos); same = np.hypot(*(pos - np.roll(pos, -1, axis=0)).T) < 4
    best_ = (0, 0); i = 0; m_ = len(same)
    while i < m_:
        if same[i]:
            j = i
            while j < m_ and same[j]: j += 1
            if j - i > best_[1] - best_[0]: best_ = (i, j)
            i = j
        else: i += 1
    if (best_[1] - best_[0])*3 < int(os.environ.get('LBAND', 24)): F(7); return None
    L0 = int((best_[0] + best_[1])//2*3); a1 = int(a1); N1 = int(N1)
    q, xy = tr(l, L0, L0 + a1, N1, maxf=900); n = len(xy) - 2
    kc = int(np.where(np.hypot(*(xy - pc).T) < rc)[0].max()) if (np.hypot(*(xy - pc).T) < rc).any() else -1
    if kc < 0 or not int(os.environ.get('CMIN', 15)) <= (np.hypot(*(xy - pc).T) < rc).sum() <= int(os.environ.get('CMAX', 60)): F(3); return None
    # [2] 허리케인: 캐링턴 뒤 길 옆 70~87(감는 쪽 spin) → 반 바퀴
    kk = [k for k in range(max(kc + 40, a1 + N1 + 5), min(n, a1 + N1 + 600)) if float(os.environ.get('RX0', 950)) < xy[k][0] < 1430 and inside(xy[k], 90) and far(l, xy[k], 220)]
    if not kk: F(4); return None
    for _ in range(25):
        k = kk[r.integers(len(kk))]; sd_ = side(r); ph_, _ = perp_pt(xy, k, sd_*U(r, 70, 87))
        if ph_[1] > xy[k][1]: sd_ = -sd_; ph_, _ = perp_pt(xy, k, sd_*U(r, 70, 87))  # 고리 중심 = 길 위쪽 → 위로 돌아 나감
        l2 = copy.deepcopy(l); l2['storm'].append(dict(p=rd(ph_), r=40.0, strong=True, spin=sd_))
        q2, xy2, inR, ok = ring_ok(l2, L0, a1, N1, ph_)
        if not ok: l2['storm'][0]['spin'] = -sd_; q2, xy2, inR, ok = ring_ok(l2, L0, a1, N1, ph_)
        if not ok: continue
        # L 띠: 같은 a1·N1로 L 0..359(6f)에서 고리 반 바퀴가 되는 비율 ≤ 45%(캐링턴이 L을 가름)
        hit = sum(ring_ok(l2, int(L), a1, N1, ph_)[3] for L in range(0, PER, 12))
        if hit/30 > float(os.environ.get('RHIT', 0.45)): F(5); continue
        l = l2; xy = xy2; n = len(xy) - 2; kx = int(inR.max()); leg = xy2[:int(inR.min())]; break
    else: F(6); return None
    return (l, L0, a1, N1, tk, xy, n, kx, leg, N1)
def complete(r, pre):
    l, L0, a1, N1, tk, xy, n, kx, leg, _ = pre; l = copy.deepcopy(l)
    def dleg(p): return float(np.hypot(*(leg - p).T).min())
    # [3] 블루 제트(S): 고리 뒤 길 옆 95~140, 빔이 돌아 나가는 길을 가로질러 밂
    ks = [k for k in range(kx + 5, min(n, kx + 90)) if inside(xy[k], 100)]
    if not ks: F(10); return None
    for _ in range(20):
        k = ks[r.integers(len(ks))]
        if os.environ.get('JET', 'along') == 'along':  # 빔이 길을 따라(위쪽에서 비스듬히) → 꺾인 각 흩어짐을 모음
            pp, dd = perp_pt(xy, k, side(r)*U(r, 45, 85)); pj = pp - dd*U(r, 30, 80); kt_ = min(k + 25, n)
            to = xy[kt_] - pj; dirj = math.degrees(math.atan2(to[1], to[0])) + U(r, -8, 8)
        else:
            pj, dd = perp_pt(xy, k, side(r)*U(r, 95, 140)); to = xy[k] - pj; dirj = math.degrees(math.atan2(to[1], to[0])) + U(r, -35, 35)
        if not inside(pj, 60) or dleg(pj) < 230 or not far(l, pj, 200): continue
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rd(pj), cls=0, ab='blue', dir=round(dirj, 1)))
        q, xy2 = tr(l2, L0, L0 + a1, N1, maxf=900)
        if (q['res'][0] == 0 or len(xy2) > kx + 150) and q['jet_f'][0] >= 3 and float(np.hypot(*(xy2[:kx] - xy[:kx]).T).max()) < 8: l = l2; xy = xy2; n = len(xy) - 2; kj = k; break
    else: F(11); return None
    if tk - N1 < 6: F(12); return None
    for _ in range(10):
        ga = int(U(r, 5, 60)); N2 = max(6, min(tk - N1, int(U(r, 6, 26)))); A2 = L0 + kj + ga
        q, xy2 = tr(l, L0, L0 + a1, N1, A2, N2)
        if q['res'][0] in (0, 4) and len(xy2) - 2 >= kj + ga + 100: xy = xy2; n = len(xy) - 2; break
    else: F('12r%d' % q['res'][0]); return None
    k2 = kj + ga + N2
    # [4] 초대질량: 밀기 2 뒤 길 옆 110~330, 고리(180)를 지나는 자리에 그때 틈이 오게 위상 맞춤
    ks2 = [k for k in range(k2 + 5, min(n, k2 + 160)) if inside(xy[k], 70)]
    if not ks2: F(13); return None
    found = False
    for k in r.choice(ks2, min(4, len(ks2)), replace=False):
        for sd2 in (1, -1):
            for off in np.arange(float(os.environ.get('SMO0', 110)), float(os.environ.get('SMO1', 330)), 6):
                p, _d = perp_pt(xy, int(k), sd2*off)
                if not inside(p, 60) or not far(l, p, 230) or dleg(p) < float(os.environ.get('SMLEG', 330)): continue
                l2 = copy.deepcopy(l); l2['smbh'].append(dict(p=rd(p), phase=round(U(r, 0, 180), 1)))
                for _it in range(4):
                    q2, xy2 = tr(l2, L0, L0 + a1, N1, A2, N2)
                    if q2['res'][0] != 19: break
                    fd = L0 + len(xy2) - 1; th = math.degrees(math.atan2(xy2[-1][1] - p[1], xy2[-1][0] - p[0]))
                    l2['smbh'][0]['phase'] = round((th - fd) % 360, 1)
                if q2['res'][0] not in (0, 4) or len(xy2) - 2 < int(k) + 100: F('13res%d' % q2['res'][0]); continue
                if np.hypot(*(xy2 - p).T).min() > float(os.environ.get('SMNEAR', 170)): F('13far'); continue
                if len(xy2) <= k2 or float(np.hypot(*(xy2[:k2] - xy[:k2]).T).max()) > 8: F('13chg'); continue  # 초대질량이 앞 길(출발·고리·제트)을 바꾸면 안 됨
                if os.environ.get('P2NEED', '1') == '1' and tr(l2, L0, L0 + a1, N1)[0]['res'][0] in (0, 1, 4): F('13p2'); continue  # 밀기 2 없으면 초대질량에 붙잡혀야
                l = l2; xy = xy2; n = len(xy) - 2; ps = p; found = True; break
            if found: break
        if found: break
    if not found: F(13); return None
    return place_goal(r, l, xy, n, ps, L0, a1, N1, A2, N2, leg)

def place_goal(r, l, xy, n, ps, L0, a1, N1, A2, N2, leg):
    def dleg(p): return float(np.hypot(*(leg - p).T).min())
    dmin = int(np.argmin(np.hypot(*(xy - ps).T)))
    kg_ = [q_ for q_ in range(dmin + 10, min(n, dmin + 200)) if inside(xy[q_], 70) and far(l, xy[q_], 130) and dleg(xy[q_]) > 150
           and float(np.hypot(*(xy[:max(q_ - 40, 1)] - xy[q_]).T).min()) > 110]
    if not kg_: F(14); return None
    a = U(r, 0, 2*math.pi); tv = U(r, 20, 45); base = l; ok = None
    # 깔때기 Goal: 기준 둘레 작은 격자 궤적이 가장 많이 지나는 길 점(바늘 Goal 방지)
    g0 = A2 - (L0 + a1 + N1)
    fax = [np.arange(max(L0 - 9, 0), L0 + 10, 3), np.arange(max(a1 - 6, 0), a1 + 7, 6), np.arange(max(N1 - 3, 0), N1 + 4),
           np.arange(max(g0 - 6, 0), g0 + 7, 6), np.array([0] + list(range(max(N2 - 3, 1), N2 + 4, 3)))]
    psto = np.array(l['storm'][0]['p']); fL = np.arange(0, PER, 12)
    mg = np.meshgrid(*fax[1:], indexing='ij'); fa1, fn1, fgg, fn2 = (x_.ravel() for x_ in mg); cnt = np.zeros(len(kg_))
    GR = 26 + sim37.REACH
    for L in np.concatenate([fax[0], fL]):
        A = L + fa1; B = A + fn1; A2_ = B + fgg
        qf = sim37.run(l, A, B, A2=A2_, B2=A2_ + fn2, L=int(L), maxf=int(L) + 1500, trace=True)
        X = np.array([t_[0] for t_ in qf['tr']]); Y = np.array([t_[1] for t_ in qf['tr']])
        ring = (np.hypot(X - psto[0], Y - psto[1]) < 88).any(axis=0); okt = ring & (fn2 > 0)
        wt = 1.0 if L in fax[0] else 0.0
        for i_, kq in enumerate(kg_):
            nr = (np.hypot(X - xy[kq][0], Y - xy[kq][1]) < GR).any(axis=0)
            cnt[i_] += wt*(nr & okt).sum() - 4.0*(nr & ~okt).sum()
    # 벌점: 허리케인 무효 변형으로 닿는 궤적 · 입력 없이(방치) 닿는 궤적
    lh = variant(l, 'hu_off')
    for L in np.concatenate([fax[0], fL]):
        A = L + fa1; B = A + fn1; A2_ = B + fgg
        qf = sim37.run(lh, A, B, A2=A2_, B2=A2_ + fn2, L=int(L), maxf=int(L) + 1500, trace=True)
        X = np.array([t_[0] for t_ in qf['tr']]); Y = np.array([t_[1] for t_ in qf['tr']])
        for i_, kq in enumerate(kg_): cnt[i_] -= 4.0*(np.hypot(X - xy[kq][0], Y - xy[kq][1]) < GR).any(axis=0).sum()
    for L in range(0, PER, 2):
        qf = sim37.run(l, [999999], [999999], L=int(L), maxf=int(L) + 1500, trace=True)
        X = np.array([t_[0][0] for t_ in qf['tr']]); Y = np.array([t_[1][0] for t_ in qf['tr']])
        for i_, kq in enumerate(kg_): cnt[i_] -= 1000.0*(np.hypot(X - xy[kq][0], Y - xy[kq][1]) < GR + 15).any()
    order = np.argsort(-cnt)
    for gi in order[:int(os.environ.get('GTRY', 6))]:
        G = xy[kg_[gi]]; l = copy.deepcopy(base); l['G'] = rd(G)
        l['clouds'].append(dict(p=rd(G + np.array([math.cos(a), math.sin(a)])*U(r, 0, 20)), r=round(U(r, 55, 70), 1), strong=True,
                                travel=(round(math.cos(a + 1.3)*tv, 1), round(math.sin(a + 1.3)*tv, 1)), phase=round(U(r, 0, 5), 2)))
        g0 = A2 - (L0 + a1 + N1)
        lax = (np.arange(max(L0 - 9, 0), L0 + 10, 3), np.arange(max(a1 - 9, 0), a1 + 10, 3), np.arange(max(N1 - 3, 0), N1 + 4),
               np.arange(max(g0 - 12, 0), g0 + 13, 4), np.arange(max(N2 - 6, 0), N2 + 7, 2))
        ax, o = lattice(l, ax=lax); W = o['res'] == 1
        Wh = lattice(variant(l, 'hu_off'), ax=lax)[1]['res'] == 1
        if int((W & ~Wh).sum()) < int(os.environ.get('GMIN', 60)): F('15w%d_g%d' % (min(W.sum()//20, 9), min((W & ~Wh).sum()//20, 9))); json.dump(dict(l=l, s=[int(L0), int(a1), int(N1), int(A2), int(N2)]), open('_t142i_f15.json', 'w'), default=float) if W.sum() > 100 else None; continue
        n2ax = (np.arange(0, PER, 6), np.arange(0, 120, 8), np.arange(0, nmax(l) + 1, 2), np.array([0]), np.array([0]))
        if (lattice(l, ax=n2ax)[1]['res'] == 1).any(axis=(1, 2, 3, 4)).mean() > 0.12: F(16); continue
        gax(g0); l['g0'] = int(g0)
        cst = (12, 15, 3, 30, 4); _, co = lattice(l, cst); cw = co['res'] == 1
        cg = goodmask(co, cw, g.wins(variant(l, 'tank_off'), cst), g.wins(variant(l, 'hu_off'), cst))
        lw = cg.any(axis=(1, 2, 3, 4)).mean(); lwa = cw.any(axis=(1, 2, 3, 4)).mean(); g.WIN_.append((round(float(lw), 2), round(float(lwa), 2)))
        if not cg.any() or lw > 0.45 or lwa > float(os.environ.get('LWAMAX', 0.6)): F(17); json.dump(dict(l=l, s=[int(L0), int(a1), int(N1), int(A2), int(N2)]), open('_t142i_f17.json', 'w'), default=float); continue
        if not idle_any(l, 3): ok = l; l['ref'] = [int(L0), int(a1), int(N1), int(A2), int(N2)]; break
        F(18)
    return ok

if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0); pre = None; allv = []
    while time.time() - t0 < secs:
        st['tries'] += 1
        if st['tries'] % int(os.environ.get('REUSE', 6)) == 1 or pre is None: pre = prefix(r)
        if pre is None: continue
        l = complete(r, pre)
        if not l: continue
        st['gen'] += 1; t1 = time.time(); gax(l['g0']); s = g.evals(l)
        if not s: print('none', round(time.time() - t1, 1), flush=True); continue
        st['ev'] += 1; print(s, round(time.time() - t1, 1), flush=True)
        allv.append((s, l)); json.dump(allv[-40:], open(f't142i_h_{seed}_all.json', 'w'), default=float)
        if s['score'] > 0:
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't142i_h_{seed}.json', 'w'), default=float)
    print(FAIL, g.WIN_); print(st, 'sec', round(time.time() - t0))
