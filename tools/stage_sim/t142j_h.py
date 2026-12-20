# T142j Stage 120 퍼즐 생성기 2판(2차 바퀴): stage120.md 다음 바퀴 추천 ② — 허리케인을 캐링턴 뒤·밀기 2 앞에.
#  출발(반복 FRB·자이언트 제트) → 밀기 1 → 캐링턴 → 허리케인 고리(꺾임 ≥ RTURN) → 밀기 2(상한, 고리 계단을 흡수) → 초대질량 원반 → 웜홀 입구(원반 고리 안 = WIN_IN 틀).
#  prefix·evals·arrivals = t142j_g 그대로. python t142j_h.py <seed> <secs> → t142j_h_<seed>.json
import sys, os, json, time, copy, math, numpy as np
import sim37, t142j_g as jg
from t142i_g import U, inside, rd, side, tr, perp_pt, turned, F, FAIL
in_fin, far = jg.in_fin, jg.far
def complete(r, pre):
    l, L0, a1, N1, tk, xy, n, kc = pre; l = copy.deepcopy(l)
    if tk - N1 < 6: F(3); return None
    # [3] 허리케인: 캐링턴 뒤 길(밀기 2 없음) 옆 70~87
    kk = [k for k in range(kc + 10, min(n, kc + 220)) if inside(xy[k], 100) and not in_fin(xy[k]) and far(l, xy[k], 200)]
    if not kk: F('h0'); return None
    ok = False
    for _ in range(12):
        k = kk[r.integers(len(kk))]; sd_ = side(r); ph_, _ = perp_pt(xy, k, sd_*U(r, 70, 87))
        if not inside(ph_, 60) or not far(l, ph_, 200) or in_fin(ph_): continue
        l2 = copy.deepcopy(l); l2['storm'] = [dict(p=rd(ph_), r=40.0, strong=True, spin=sd_)]
        for spin in (sd_, -sd_):
            l2['storm'][0]['spin'] = spin
            q2, xy2 = tr(l2, L0, L0 + a1, N1, maxf=1300)
            inR = np.where(np.hypot(*(xy2 - ph_).T) < 88)[0]
            if q2['res'][0] in (0, 4) and len(inR) and len(xy2) - 2 > inR.max() + 200 \
                    and turned(xy2, max(inR.min() - 4, 0), inR.max() + 4) > math.radians(float(os.environ.get('RTURN', 40))):
                ok = True; break
        if ok: break
    if not ok: F('h1'); return None
    l = l2; xy = xy2; n = len(xy) - 2; kR = int(inR.max())
    # [4] 밀기 2: 고리 나온 뒤 5~50f, 그 뒤 초대질량
    for _ in range(8):
        ga = int(U(r, 5, 50)); N2 = int(min(tk - N1, U(r, 6, 30))); A2 = L0 + kR + ga
        q, xy2 = tr(l, L0, L0 + a1, N1, A2, N2, maxf=1300)
        if q['res'][0] in (0, 4) and len(xy2) - 2 >= kR + ga + N2 + 200: xy = xy2; n = len(xy) - 2; break
    else: F('p2'); return None
    k2 = kR + ga + N2
    ks2 = [k for k in range(k2 + 5, min(n, k2 + 200)) if inside(xy[k], 70) and not in_fin(xy[k])]
    if not ks2: F('s0'); return None
    for k in r.choice(ks2, min(4, len(ks2)), replace=False):
        for sd2 in (1, -1):
            for off in np.arange(float(os.environ.get('SMO0', 230)), float(os.environ.get('SMO1', 380)), 8):
                p, _ = perp_pt(xy, int(k), sd2*off)
                if not inside(p, 60) or in_fin(p) or not far(l, p, 250): continue
                l2 = copy.deepcopy(l); l2['smbh'] = [dict(p=rd(p), phase=round(U(r, 0, 360), 1))]
                for _it in range(4):
                    q2, xy2 = tr(l2, L0, L0 + a1, N1, A2, N2, maxf=1300)
                    if q2['res'][0] != 19: break
                    fd = L0 + len(xy2) - 1; th = math.degrees(math.atan2(xy2[-1][1] - p[1], xy2[-1][0] - p[0]))
                    l2['smbh'][0]['phase'] = round((th - fd) % 360, 1)
                if q2['res'][0] not in (0, 4) or len(xy2) - 2 < int(k) + 120: F('s4r'); continue
                dd = np.hypot(*(xy2 - p).T)
                if (dd < sim37.DISK_RADIUS + 8).sum() == 0: F('sfar'); continue
                if float(np.hypot(*(xy2[:k2] - xy[:k2]).T).max()) > 8: F('schg'); continue
                kin = [q_ for q_ in range(len(xy2) - 2) if 75 < dd[q_] < 160]
                if not kin: F('sin'); continue
                W = xy2[kin[r.integers(len(kin))]]
                l2['worm'] = [dict(p=rd(W), partner=1, off=(0.0, 0.0)), dict(p=jg.WEXIT, partner=0, off=(0.0, 0.0))]
                l2['G'] = rd(W); l2['GR'] = 22.0 + sim37.REACH
                l2['ref'] = [int(L0), int(a1), int(N1), int(A2 - (L0 + a1 + N1)), int(N2)]
                return l2
    F('s5'); return None
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0); pre = None
    while time.time() - t0 < secs:
        st['tries'] += 1
        if st['tries'] % int(os.environ.get('REUSE', 4)) == 1 or pre is None: pre = jg.prefix(r)
        if pre is None: continue
        l = complete(r, pre)
        if not l: continue
        st['gen'] += 1
        t1 = time.time(); s = jg.evals(l); print(s, round(time.time() - t1, 1), flush=True)
        if s and s.get('score', 0) > 0:
            best.append((s, l)); best.sort(key=lambda o_: -o_[0]['score']); json.dump(best[:15], open(f't142j_h_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
