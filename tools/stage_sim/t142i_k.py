# T142i Stage 119 생성기 3판(INBOX 2026-12-20 10:58 추천 (a)): 출발 → 밀기 1(상한까지, a1 = 초대질량 원반 틈 맞춤 = 판단 ③)
#  → 초대질량 곁(출발 길, 캐링턴 앞) → 캐링턴 가장자리 현(L 띠 = 판단 ①) → 허리케인 고리 45~60° → 블루 제트 → 밀기 2(판단 ④)
#  → 떠다니는 암흑 성운 속 Goal(고리 나간 뒤 길 500px 안 — 고리 계단을 키우는 증폭기 없음). 급유선 = 별 길(별도).
#  평가·격자 = t142i_g. 1f 띠 검사(band1)를 생성기 안에서 함(③-20).
# python t142i_k.py <seed> <secs> → t142i_k_<seed>.json  (sim37, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, math, numpy as np
os.environ.setdefault('GMIN0', '0'); os.environ.setdefault('GMAX', '160')
import sim37, t142i_g as g
MAPW = int(os.environ.get('MAPW', 1600)); g.W_ = MAPW
from t142i_g import U, inside, rd, side, tr, perp_pt, turned, far, lattice, variant, goodmask, idle_any, PER, nmax, F, FAIL
CFLIP = float(os.environ.get('CFLIP', 2.0))
NB = []
GLEN = float(os.environ.get('GLEN', 650))

def plen(xy, k0, k1): return float(np.hypot(*np.diff(xy[k0:k1 + 1], axis=0).T).sum()) if k1 > k0 else 0.0

def ring_turn(l, L, a1, N1, ph_):
    q2, xy2 = tr(l, L, L + a1, N1, maxf=900); inR = np.where(np.hypot(*(xy2 - ph_).T) < 88)[0]
    if q2['res'][0] not in (0, 4) or not len(inR) or len(xy2) - 2 < inR.max() + 60: return q2, xy2, inR, None
    return q2, xy2, inR, math.degrees(turned(xy2, max(inR.min() - 4, 0), inR.max() + 4))

def prefix(r):
    vm = float(round(U(r, float(os.environ.get('VMA', 640)), float(os.environ.get('VMB', 720))))); v = vm - U(r, 0, 15); y0 = U(r, 100, 656); va = np.radians(U(r, -45, 45) if 250 < y0 < 500 else (U(r, -45, 0) if y0 >= 500 else U(r, 0, 45)))
    l = dict(ship=(90.0, round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, MAPW, 756),
             fuel=round(U(r, 0.75, 1.0), 2), margin=160.0, vmax=vm,
             planets=[], geo=[], storm=[], smbh=[], turret=[], clouds=[])
    tk = int(l['fuel']*60); L0 = int(r.integers(0, PER))
    q, xy = tr(l, L0, maxf=600)
    # [1] 초대질량: 밀기 1 끝 뒤 출발 길 x 300~650 곁(옆 110~300), 원반(180)을 지나는 때 틈이 오게 위상 맞춤
    ks = [k for k in range(20, len(xy) - 2) if float(os.environ.get('SX0', 280)) < xy[k][0] < float(os.environ.get('SX1', 800)) and inside(xy[k], 100)]
    if not ks: F(1); return None
    found = False
    for k in r.choice(ks, min(5, len(ks)), replace=False):
        sd = side(r)
        def sm_at(off, ph):
            p, _ = perp_pt(xy, int(k), sd*off)
            l2 = copy.deepcopy(l); l2['smbh'].append(dict(p=rd(p), phase=float(ph)))
            q2, xy2 = tr(l2, L0, maxf=900)
            d_ = np.hypot(*(xy2 - p).T); km_ = int(np.argmin(d_))
            ok_ = q2['res'][0] in (0, 4) and d_.min() < float(os.environ.get('SMNEAR', 178)) and len(xy2) - 2 > km_ + 40 and d_[-1] > 260
            return p, l2, q2, xy2, ok_
        offs = np.arange(float(os.environ.get('SO0', 190)), float(os.environ.get('SO1', 320)), 5.0); r.shuffle(offs)
        for off in offs[:int(os.environ.get('NOFF', 10))]:
            p, _ = perp_pt(xy, int(k), sd*off)
            if not inside(p, 90): continue
            oks = np.array([sm_at(off, ph)[4] for ph in range(0, 360, 4)]) if any(sm_at(off, ph)[4] for ph in range(0, 360, 20)) else np.zeros(90, bool)
            if not oks.any(): F('2ph'); continue
            # 산 위상의 가장 긴 띠(원형) 가운데
            o2 = np.concatenate([oks, oks]); bl, bs, i = 0, 0, 0
            while i < len(oks):
                if o2[i]:
                    j = i
                    while j < i + len(oks) and o2[j]: j += 1
                    if j - i > bl: bl, bs = j - i, i
                    i = j
                else: i += 1
            if bl*4 < float(os.environ.get('PHB', 24)): F('2phb'); continue
            p, l2, q2, xy2, _ = sm_at(off, ((bs + bl/2)*4) % 360); l2['smbh'][0]['phase'] = round(l2['smbh'][0]['phase'], 1); l2['phb'] = int(bl*4)
            if q2['res'][0] not in (0, 4) or len(xy2) - 2 < int(np.argmin(np.hypot(*(xy2 - p).T))) + 80: F('2r%d' % q2['res'][0]); continue
            dmin_ = np.hypot(*(xy2 - p).T)
            if dmin_.min() > float(os.environ.get('SMNEAR', 178)): F('2far'); continue                                     # 원반(180)을 지나야
            km = int(np.argmin(dmin_)); kout = km + int(np.argmax(dmin_[km:] > 260)) if (dmin_[km:] > 260).any() else -1
            if kout < 0 or not inside(xy2[min(kout + 30, len(xy2) - 1)], 60) or len(xy2) - 2 < kout + 30: F('2out'); continue  # 오른쪽으로 빠져나가야
            # 판단 ③: 밀기 1 없거나 다른 때면 원반에 걸려야(입력 없는 L0 = DISK 또는 블랙홀)
            if os.environ.get('IDLEKILL', '0') == '1' and tr(l2, L0)[0]['res'][0] in (0, 1, 4): F('2idle'); continue
            l = l2; xy = xy2; ps = p; ksm = kout; found = True; break
        if found: break
    if not found: F(2); return None
    # 밀기 1: 초대질량 빠져나간 뒤(상한에서 떨어진 속력을 다시 올림)
    a1 = int(ksm + r.integers(0, 25)); N1 = int(r.integers(max(18, tk//2), tk - 6))
    q, xy = tr(l, L0, L0 + a1, N1, maxf=900)
    if q['res'][0] not in (0, 4) or len(xy) - 2 < a1 + 60: F('2p'); return None
    # [2] 캐링턴: 밀기 1 시작 뒤 길 위 가장자리 현(r 80~100)
    ks = [k for k in range(a1 + 5, min(len(xy) - 2, a1 + 150)) if inside(xy[k], 100) and far(l, xy[k], 280)]
    if not ks: F(3); return None
    rc = U(r, 80, 100); pc, _ = perp_pt(xy, ks[r.integers(len(ks))], side(r)*rc*U(r, 0.55, 0.85))
    l['geo'].append(dict(p=rd(pc), r=round(rc, 1), flip=CFLIP, phase=round(U(r, 0, CFLIP), 2), strong=True))
    q, xy = tr(l, L0, L0 + a1, N1, maxf=900)
    inC = np.hypot(*(xy - pc).T) < rc
    if q['res'][0] not in (0, 4) or not 12 <= inC.sum() <= 60: F(4); return None
    kc = int(np.where(inC)[0].max())
    # L 띠: 같은 a1·N1, L 0..359(3f) — 캐링턴 뒤 kc+60 자리가 같은 가장 긴 띠의 가운데를 L0로
    kq = kc + 60; pos = []
    for L in range(0, PER, 3):
        _, xq = tr(l, L, L + a1, N1, maxf=kq + 1); pos.append(xq[min(kq, len(xq) - 1)] if len(xq) > kq else np.array([-1e4*(L + 1), 0.0]))
    pos = np.array(pos); same = np.hypot(*(pos - np.roll(pos, -1, axis=0)).T) < 4
    best_ = (0, 0); i = 0
    while i < len(same):
        if same[i]:
            j = i
            while j < len(same) and same[j]: j += 1
            if j - i > best_[1] - best_[0]: best_ = (i, j)
            i = j
        else: i += 1
    if (best_[1] - best_[0])*3 < int(os.environ.get('LBAND', 24)): F(5); return None
    L0 = int((best_[0] + best_[1])//2*3)
    q, xy = tr(l, L0, L0 + a1, N1, maxf=900); n = len(xy) - 2
    if q['res'][0] not in (0, 4) or n < kc + int(os.environ.get('KC2', 80)): F(6); return None
    # [3] 허리케인: 캐링턴 뒤 길 옆 70~87 → 45~60° 꺾임
    kk = [k for k in range(kc + 20, min(n - 60, kc + 260)) if inside(xy[k], 110) and far(l, xy[k], 230)]
    if not kk: F(7); return None
    for _ in range(30):
        k = kk[r.integers(len(kk))]; sd_ = side(r); ph_, _ = perp_pt(xy, k, sd_*U(r, 70, 87))
        if not inside(ph_, 100) or not far(l, ph_, 230): continue
        for spin in (sd_, -sd_):
            l2 = copy.deepcopy(l); l2['storm'].append(dict(p=rd(ph_), r=40.0, strong=True, spin=spin))
            q2, xy2, inR, tu = ring_turn(l2, L0, a1, N1, ph_)
            if tu is not None and inR.min() > 20 and float(os.environ.get('TU0', 42)) <= tu <= float(os.environ.get('TU1', 65)): break
        else: continue
        l = l2; xy = xy2; n = len(xy) - 2; kx = int(inR.max()); leg = xy2[:int(inR.min())]; break
    else: F(8); return None
    return (l, L0, a1, N1, tk, xy, n, kx, leg)

def complete(r, pre):
    l, L0, a1, N1, tk, xy, n, kx, leg = pre; l = copy.deepcopy(l)
    def dleg(p): return float(np.hypot(*(leg - p).T).min())
    # [4] 블루 제트(S): 고리 뒤 길 옆, 빔이 길을 따라 비스듬히 밂
    ks = [k for k in range(kx + 3, min(n, kx + 35)) if inside(xy[k], 100)]
    if not ks: F(10); return None
    for _ in range(20):
        k = ks[r.integers(len(ks))]
        pp, dd = perp_pt(xy, k, side(r)*U(r, 45, 85)); pj = pp - dd*U(r, 30, 80); to = xy[min(k + 25, n)] - pj
        dirj = math.degrees(math.atan2(to[1], to[0])) + U(r, -8, 8)
        if not inside(pj, 60) or dleg(pj) < 200 or not far(l, pj, 180): continue
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rd(pj), cls=0, ab='blue', dir=round(dirj, 1)))
        q, xy2 = tr(l2, L0, L0 + a1, N1, maxf=900)
        if len(xy2) > kx + 50 and q['jet_f'][0] >= 3 and float(np.hypot(*(xy2[:kx] - xy[:kx]).T).max()) < 8: l = l2; xy = xy2; n = len(xy) - 2; kj = k; break
    else: F(11); return None
    if tk - N1 < 6: F(12); return None
    for _ in range(10):
        ga = int(U(r, 3, 20)); N2 = max(6, min(tk - N1, int(U(r, 6, 16)))); A2 = L0 + kj + ga
        q, xy2 = tr(l, L0, L0 + a1, N1, A2, N2)
        if len(xy2) - 2 >= kj + ga + 30: xy = xy2; n = len(xy) - 2; break
    else: F(13); return None
    # [5] Goal: 밀기 2 뒤, 고리 나간 뒤 길 ≤ GLEN, 출발 길·천체에서 떨어짐. 깔때기 = 둘레 격자 궤적이 가장 많이 지나는 점
    kg_ = [q_ for q_ in range(kj + ga + N2 + 5, n) if plen(xy, kx, q_) <= GLEN and inside(xy[q_], 70) and far(l, xy[q_], 120) and dleg(xy[q_]) > 150]
    if not kg_: F(14); return None
    g0 = A2 - (L0 + a1 + N1)
    fax = [np.arange(max(L0 - 9, 0), L0 + 10, 3), np.arange(max(a1 - 6, 0), a1 + 7, 3), np.arange(max(N1 - 3, 0), N1 + 4),
           np.arange(max(g0 - 6, 0), g0 + 7, 6), np.array([0] + list(range(max(N2 - 3, 1), N2 + 4, 3)))]
    psto = np.array(l['storm'][0]['p']); mg = np.meshgrid(*fax[1:], indexing='ij'); fa1, fn1, fgg, fn2 = (x_.ravel() for x_ in mg); cnt = np.zeros(len(kg_))
    GR = 26 + sim37.REACH; lh = variant(l, 'hu_off')
    for L in fax[0]:
        A = L + fa1; B = A + fn1; A2_ = B + fgg
        for lv, wgt in ((l, 1.0), (lh, -4.0)):
            qf = sim37.run(lv, A, B, A2=A2_, B2=A2_ + fn2, L=int(L), maxf=int(L) + 1500, trace=True)
            X = np.array([t_[0] for t_ in qf['tr']]); Y = np.array([t_[1] for t_ in qf['tr']])
            okt = (np.hypot(X - psto[0], Y - psto[1]) < 88).any(axis=0) & (fn2 > 0) if wgt > 0 else np.ones(len(fn2), bool)
            for i_, kq in enumerate(kg_):
                nr = (np.hypot(X - xy[kq][0], Y - xy[kq][1]) < GR).any(axis=0)
                cnt[i_] += (wgt*(nr & okt).sum() - 4.0*(nr & ~okt).sum()) if wgt > 0 else wgt*nr.sum()
    for L in range(0, PER, 2):
        qf = sim37.run(l, [999999], [999999], L=int(L), maxf=int(L) + 1500, trace=True)
        X = np.array([t_[0][0] for t_ in qf['tr']]); Y = np.array([t_[1][0] for t_ in qf['tr']])
        for i_, kq in enumerate(kg_): cnt[i_] -= 1000.0*(np.hypot(X - xy[kq][0], Y - xy[kq][1]) < GR + 15).any()
    base = l; a = U(r, 0, 2*math.pi); tv = U(r, 20, 45)
    for gi in np.argsort(-cnt)[:int(os.environ.get('GTRY', 5))]:
        G = xy[kg_[gi]]; l = copy.deepcopy(base); l['G'] = rd(G)
        l['clouds'].append(dict(p=rd(G + np.array([math.cos(a), math.sin(a)])*U(r, 0, 20)), r=round(U(r, 55, 70), 1), strong=True,
                                travel=(round(math.cos(a + 1.3)*tv, 1), round(math.sin(a + 1.3)*tv, 1)), phase=round(U(r, 0, 5), 2)))
        ref = [int(L0), int(a1), int(N1), int(A2), int(N2)]
        if sim37.run(l, [L0 + a1], [L0 + a1 + N1], A2=[A2], B2=[A2 + N2], L=int(L0), maxf=int(L0) + 1500)['res'][0] != 1: F('15ref'); continue
        b = band1(l, ref)
        if min(b) < int(os.environ.get('BMIN', 6)): F('15b%d' % int(np.argmin(b))); NB.append(dict(b=b, ref=ref, l=l)); print('nb', b, flush=True); json.dump(NB[-30:], open('_t142i_k_nb.json', 'w'), default=float); continue
        l['g0'] = int(g0); l['ref'] = ref; l['band'] = b
        os.environ['GMIN0'] = str(max(0, g0 - 80)); os.environ['GMAX'] = str(g0 + 80)
        cst = (12, 15, 3, 20, 4); _, co = lattice(l, cst); cw = co['res'] == 1
        cg = goodmask(co, cw, cw, g.wins(variant(l, 'hu_off'), cst))
        lw = cg.any(axis=(1, 2, 3, 4)).mean(); lwa = cw.any(axis=(1, 2, 3, 4)).mean(); g.WIN_.append((round(float(lw), 2), round(float(lwa), 2)))
        if not cg.any() or lwa > float(os.environ.get('LWAMAX', 0.6)): F(17); continue
        if idle_any(l, 1): F(18); continue
        return l
    return None

def band1(l, ref, w=12, star=False):
    """기준 둘레 1f 띠: 축마다 기준을 품은 이긴 구간 길이(L, a1, N1, gap, N2)."""
    L0, a1, N1, A2, N2 = ref; g0 = A2 - (L0 + a1 + N1); out = []
    for ax in range(5):
        d = np.arange(-w, w + 1); Ls = np.full(len(d), L0); A = np.full(len(d), a1); N = np.full(len(d), N1); G_ = np.full(len(d), g0); M = np.full(len(d), N2)
        [Ls, A, N, G_, M][ax][:] += d
        ok = np.zeros(len(d), bool)
        for Lv in np.unique(Ls):
            m = Ls == Lv; s_ = Lv + A[m]; b_ = s_ + np.maximum(N[m], 0); a2 = b_ + np.maximum(G_[m], 0)
            q = sim37.run(l, s_, b_, A2=a2, B2=a2 + np.maximum(M[m], 0), L=int(Lv), maxf=int(Lv) + 1500)
            ok[m] = (q['res'] == 1) & ((np.asarray(q['got']) > 0) if star else True)
        c = w; lo = c; hi = c
        while lo > 0 and ok[lo - 1]: lo -= 1
        while hi < len(d) - 1 and ok[hi + 1]: hi += 1
        out.append(int(hi - lo + 1) if ok[c] else 0)
    return out

if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0); pre = None
    while time.time() - t0 < secs:
        st['tries'] += 1
        if st['tries'] % int(os.environ.get('REUSE', 4)) == 1 or pre is None: pre = prefix(r)
        if pre is None: continue
        l = complete(r, pre)
        if not l: continue
        st['gen'] += 1; print('gen', l['ref'], l['band'], g.WIN_[-1], round(time.time() - t0), flush=True)
        best.append(l); json.dump(best, open(f't142i_k_{seed}.json', 'w'), default=float)
    print(FAIL, g.WIN_); print(st, 'sec', round(time.time() - t0))
