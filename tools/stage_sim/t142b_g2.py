# T142b 생성기 2: 웜홀 입구를 초대질량 고리 안쪽에 — 틈이 올 때 들어가야 입구에 닿음(빠져나올 필요 없음 → 덜 혼돈).
#  펄서 꺼짐 출발 → 원본 블랙홀 곁 → 밀기 1 → 고리 틈 → 고리 안 웜홀 입구 → 출구 → 반사판 → 밀기 2 → 행성 L → Goal.
# python t142b_g2.py <seed> <secs> → t142b_h_<seed>.json
import sys, os, json, time, copy, numpy as np, t142b_g as S, t142b_rob as R
from t142b_g import U, inside, tk, tr, alive, perp_pt, far, side, F, FAIL, PER
def gen(r):
    v = U(r, 150, 230); y0 = U(r, 200, 556); va = np.radians(U(r, -15, 15))
    l = dict(ship=(90.0, round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, 1440, 756), fuel=round(U(r, 0.5, 0.9), 2),
             margin=160.0, vmax=float(int(U(r, 480, 620)/20)*20), planets=[], bh=[], smbh=[], refl=[], worm=[])
    on = round(U(r, 1.2, 1.8), 2); off = round(3.0 - on, 2); ph = round(U(r, 0, 3.0), 2)
    px_, po_, sg = U(r, 220, 420), U(r, 160, 260), side(r)
    if not inside((px_, y0 + sg*po_), 40): sg = -sg
    l['pulsar'] = [dict(p=(round(px_, 1), round(y0 + sg*po_, 1)), on=on, off=off, phase=ph)]
    if not inside(l['pulsar'][0]['p'], 40): F(0); return None
    L0 = int((round(on*60) - round(ph*60)) % PER)
    A1 = int(r.integers(0, 120)); N1 = int(U(r, 0.3, 0.75)*tk(l))
    q, xy = tr(l, L0, A1, N1, maxf=500)
    ks = [k for k in range(len(xy)) if 380 < xy[k][0] < 650 and inside(xy[k], 60)]
    if not ks: F(1); return None
    for _ in range(8):
        k = ks[r.integers(len(ks))]; o_ = U(r, 200, 320); sg = side(r)
        pb, _ = perp_pt(xy, k, sg*o_)
        if not inside(pb, 80): pb, _ = perp_pt(xy, k, -sg*o_)
        if not inside(pb, 80): continue
        l['bh'] = [(round(float(pb[0]), 1), round(float(pb[1]), 1))]
        q2, x2 = tr(l, L0, A1, N1, maxf=700)
        if alive(q2, x2, A1 + N1 + 120) and np.hypot(*(x2 - pb).T).min() < 300: q, xy = q2, x2; break
    else: F(2); return None
    kb = int(np.argmin(np.hypot(*(xy - pb).T)))
    ks = [k for k in range(kb + 10, len(xy)) if 520 < xy[k][0] < 1250 and inside(xy[k], 40)]
    if not ks: F(4); return None
    # 초대질량: 길 옆에 두고, 고리 안(중심 거리 60~150)에 들어간 첫 자리에 입구 — 틈 위상을 훑어 들어가는 것
    okp = []
    for k in r.choice(ks, min(2, len(ks)), replace=False):
        for off in np.arange(40, 330, 40):
            for sg in (-1, 1):
                ps, _ = perp_pt(xy, int(k), sg*(off + U(r, 0, 40))); l['smbh'] = []
                if not inside(ps, 190) or not far(l, ps, 300): continue
                l['smbh'] = [dict(p=(round(float(ps[0]), 1), round(float(ps[1]), 1)), phase=0.0)]
                for phd in range(int(r.integers(0, 15)), 180, 15):
                    l['smbh'][0]['phase'] = float(phd); q2, x2 = tr(l, L0, A1, N1, maxf=900)
                    dd = np.hypot(*(x2 - ps).T); kin = [j for j in range(len(dd)) if dd[j] < U(r, 70, 150)]
                    if kin and kin[0] + 2 < len(dd): okp.append((l['smbh'][0]['p'], phd, x2[kin[0]]))
    if not okp: F(5); return None
    sp, phd, W1 = okp[r.integers(len(okp))]; l['smbh'] = [dict(p=sp, phase=float(phd))]
    for _ in range(30):
        W2 = np.array([U(r, 150, 1290), U(r, 100, 656)])
        if np.hypot(*(W2 - np.array(sp))) > 420 and far(l, W2, 200): break
    else: F(8); return None
    l['worm'] = [dict(p=(round(float(W1[0]), 1), round(float(W1[1]), 1)), partner=1, off=(0.0, 0.0)),
                 dict(p=(round(float(W2[0]), 1), round(float(W2[1]), 1)), partner=0, off=(0.0, 0.0))]
    q, xy = tr(l, L0, A1, N1, maxf=1300); n = len(xy) - 2
    if not q['warped'][0] or not alive(q, xy, 0): F(9); return None
    w0 = int(np.argmin(np.hypot(*(xy - W2).T)))
    if not alive(q, xy, w0 + 60): F(9); return None
    # 반사판: 출구 뒤 길 위, 꺾임 50~120°
    base = copy.deepcopy(l); xy0 = xy
    ks = [j for j in range(w0 + 8, min(len(xy0) - 2, w0 + 120)) if inside(xy0[j], 70) and far(l, xy0[j], 110)]
    if not ks: F(6); return None
    for _ in range(8):
        l = copy.deepcopy(base)
        j = ks[r.integers(len(ks))]; d = xy0[j + 1] - xy0[j - 1]; d = d/np.hypot(*d); phi = side(r)*np.radians(U(r, 50, 120))
        d2 = np.array([d[0]*np.cos(phi) - d[1]*np.sin(phi), d[0]*np.sin(phi) + d[1]*np.cos(phi)]); ax_ = d + d2
        c = xy0[j] + d*6
        l['refl'] = [dict(p=(round(float(c[0]), 1), round(float(c[1]), 1)), ang=round(float(np.arctan2(ax_[1], ax_[0]) % np.pi), 3), len=round(U(r, 120, 200), 1))]
        q, xy = tr(l, L0, A1, N1, maxf=1300)
        if q['bounces'][0] >= 1 and alive(q, xy, j + 60): break
    else: F(7); return None
    kr = j; base = copy.deepcopy(l)
    for _ in range(12):
        l = copy.deepcopy(base)
        A2 = kr + int(U(r, 0, 40)); N2 = max(4, int(U(r, 0.5, 1.0)*(tk(l) - N1)))
        q, xy = tr(l, L0, A1, N1, A2, N2, maxf=1500); n = len(xy) - 2
        if not alive(q, xy, A2 + 100): F(10); continue
        ks = [m for m in range(A2 + N2 // 2, min(n, A2 + 200)) if inside(xy[m], 80)]
        if not ks: F(11); continue
        m = ks[r.integers(len(ks))]; pL, _ = perp_pt(xy, m, side(r)*U(r, 110, 180))
        if not inside(pL, 80) or not far(l, pL, 200): F(11); continue
        l['planets'].append(dict(p=(round(float(pL[0]), 1), round(float(pL[1]), 1)), cls=2))
        q, xy = tr(l, L0, A1, N1, A2, N2, maxf=1500); n = len(xy) - 2
        qb, xb = tr(l, L0, A1, N1, A2, 0, maxf=1500)
        nb = int(np.argmin(np.hypot(*(xy - pL).T)))
        kg = [g for g in range(nb + 15, min(n, nb + 300)) if inside(xy[g], 60) and far(l, xy[g], 100)
              and (float(np.hypot(*(xb - xy[g]).T).min()) if len(xb) else 999.0) > 80 and float(np.hypot(*(xy[:max(w0, 1)] - xy[g]).T).min()) > 200]
        if not kg: F(12); continue
        G = xy[kg[r.integers(len(kg))]]; l['G'] = (round(float(G[0]), 1), round(float(G[1]), 1)); return l
    return None
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    os.environ['NEEDBO'] = '1'
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = S.evals(l)
        if not s: continue
        st['ev'] += 1; print(round(time.time() - t0), s, flush=True)
        if s['score'] > 0:
            os.environ.pop('NEEDBO'); rb = R.robust_best(l, 60, st=(12, 8, 4, 16, 4)); os.environ['NEEDBO'] = '1'
            s['score2'] = s['score'] * min(1.0, rb['rb']/6)**2 if rb else 0.0
            if rb: s.update(rb)
            print('  rob', rb, s['score2'], flush=True)
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score2']); json.dump(best[:15], open(f't142b_h_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
