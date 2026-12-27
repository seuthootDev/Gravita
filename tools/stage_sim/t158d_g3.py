# T158d Stage 149 층 3 생성기(층 1·2 통과본 위에). 세 층 같은 지도라 L3 요소(웜홀·청색 거성·강화 TGF)와 Goal은 모든 층에 있음(148과 같음)
#  -> 끝에 층 1(L 1f)·층 2(거친 격자)·방치 다시 잼.
#  셋째 바퀴 흐름(층 3 방치 길은 ●에 안 닿음 — 밀어야 닿음, 층 2와 같은 앞길):
#  출발 L + 밀기 -> ● 가속 반사판 -> (그대로면 초대질량에 삼켜짐) ▲ 태양풍 띠가 초대질량에서 먼 쪽으로 들어 올림 -> ◆ 불안정 웜홀 입구
#  (닿는 때 = 출구 A/B, 출발 L이 고름) -> 출구 A -> 청색 거성 곁 -> 강화 TGF 곁 -> Goal = 온전한 다발만 가는 칸(● 없이·▲ 없이·웜홀 없이·출구 B·방치가 안 감).
# python t158d_g3.py <in.json> <idx> <seed> <secs> -> t158d_l3_<seed>.json   env: DBG AM3
import sys, json, time, copy, os, math, numpy as np, t158d_g as g
NMS = []; KP = []; V_ = np.array; FAIL = g.FAIL; LW = np.arange(0, g.PER, 4); no = g.no; dist = g.dist; inb = g.inb; rd = g.rd
def mask_win12(l, dl=1):  # 층 1·2 이긴 길이 가는 칸(번짐 1) — 입구·출구·거성·TGF·Goal을 여기 두지 않음
    w1 = np.nonzero(g.sweep(l, Ls=g.L1)['res'] == 17)[0]; q1 = g.go(l, [w1, 0, 0], 1, trace=True); X1, Y1 = g.paths(q1)
    G = g.grid2(l, sL=8, sA=8, sN=4); idx = np.argwhere(G); idx = idx[np.random.default_rng(0).permutation(len(idx))[:400]]
    q2 = g.go(l, [idx[:, 0]*8, idx[:, 1]*8, 3 + idx[:, 2]*4], 2, trace=True); X2, Y2 = g.paths(q2)
    return g.dil((g.dens(X1, Y1).any(0) | g.dens(X2, Y2).any(0)).astype(int), dl) > 0
def cell(p): return int(p[0]//40), int(p[1]//40)
def free(Mk, p): a, b = cell(p); return 0 <= a < Mk.shape[0] and 0 <= b < Mk.shape[1] and not Mk[a, b]
def bundle3(r, l, n, Am, **kw):
    t = g.tk(l, 3); X = [r.integers(0, g.PER, n), r.integers(0, Am, n), r.integers(3, t + 1, n)]; return X, g.go(l, X, 3, 1100, trace=True, **kw)
def grid3(l, Am, sL=8, sA=10, sN=4, **kw):  # 층 3 격자 L x A x N(0 = 안 밂) -> Goal bool
    t = g.tk(l, 3); Ls = np.arange(0, g.PER, sL); As = np.arange(0, Am, sA); Ns = np.r_[0, np.arange(3, t + 1, sN)]
    LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]
    return (g.go(l, [LL, AA, NN], 3, 1100, **kw)['res'] == 1).reshape(len(Ls), len(As), len(Ns))
def runs_near(Xq, Yq, P, rr):
    d = np.hypot(Xq - P[0], Yq - P[1]); ok = np.nanmin(d, 0) < rr; return ok, np.where(ok, np.argmax(np.nan_to_num(d, nan=1e9) < rr, 0), 10**6)
def nowo(l): return dict(copy.deepcopy(l), L3=dict(copy.deepcopy(l['L3']), worm=[]))
def st3(r, l, Mk, Mk0):
    sm = V_(l['smbh'][0]['p']); RP = V_(l['EA']['refl'][0]['p']); pm = V_(l['planets'][0]['p']); Am = int(os.environ.get('AM3', 300)); DBG = os.environ.get('DBG')
    l1 = copy.deepcopy(l); l1['fu'][2] = round(float(r.uniform(.3, .55)), 2); l1['L3'] = {}
    X, q = bundle3(r, l1, 5000, Am); Xq, Yq = g.paths(q); hit, kR = runs_near(Xq, Yq, RP, 40); hi = np.nonzero(hit)[0]
    if len(hi) < 100: return no('3r0')
    Xh = [x[hi] for x in X]; Pno = g.dens(*g.paths(g.go(l1, X, 3, 1100, elA=None, trace=True))).any(0)  # ● 없는 다발
    for _ in range(12):
        # ▲: ●에 튕긴 길 위, 초대질량에서 먼 쪽으로 들어 올림
        i = int(r.choice(hi)); e = int(np.sum(~np.isnan(Xq[:, i]))) - 2; kk = [k for k in range(kR[i] + 8, min(e, kR[i] + int(os.environ.get('K2M', 90)))) if inb((Xq[k, i], Yq[k, i]), 100)]
        if not kk: no('3w0'); continue
        k2 = int(r.choice(kk)); cc = V_([Xq[k2, i], Yq[k2, i]]); hb = math.degrees(math.atan2(Yq[k2, i] - Yq[k2 - 2, i], Xq[k2, i] - Xq[k2 - 2, i]))
        away = math.degrees(math.atan2(cc[1] - sm[1], cc[0] - sm[0])); sg = 1 if ((away - hb + 540) % 360 - 180) > 0 else -1
        sz = [int(r.uniform(160, 240)), int(r.uniform(90, 140))]; ang = round((hb + sg*r.uniform(55, 115) + 180) % 360 - 180, 1)
        if dist(cc, RP) < math.hypot(*sz)/2 + 40 or dist(cc, sm) < 200: no('3w1'); continue
        l2 = copy.deepcopy(l1); l2['EB'] = dict(wind=[dict(p=rd(cc), size=sz, ang=ang, acc=120.0, strong=True)])
        qb = g.go(l2, Xh, 3, 1100, trace=True); Xb, Yb = g.paths(qb); svb = g.alive_to(qb, int(np.median(kR[hi])) + 150)
        if DBG: print('svb', round(float(svb.mean()), 2), flush=True)
        if svb.mean() < float(os.environ.get('SVB', .3)): no('3w2'); continue
        # 입구: ▲ 길 위, 층 1·2 이긴 길·● 없는·▲ 없는 다발 밖
        # 입구: ▲ 뒤 살아남은 길이 모이는 10px 칸(입구 판정 22px) — 층 1·2 이긴 길 칸(번짐 없이) 밖
        sv = np.nonzero(svb)[0]; Ein = None; c10 = 10; H10 = np.zeros((g.W//c10 + 1, g.H//c10 + 1), int)
        for jj in sv:
            ej = int(np.sum(~np.isnan(Xb[:, jj]))) - 1; f0 = int(kR[hi][jj]) + 20; xs, ys = Xb[f0:min(ej, f0 + 220), jj], Yb[f0:min(ej, f0 + 220), jj]
            ok = (xs > 0) & (xs < g.W) & (ys > 0) & (ys < g.H); cl = set(zip((xs[ok]//c10).astype(int).tolist(), (ys[ok]//c10).astype(int).tolist()))
            for a, b in cl: H10[max(0, a-1):a+2, max(0, b-1):b+2] += 1
        order = np.argsort(-H10.ravel())[:400]
        for o in order[r.permutation(len(order))[:60]] if os.environ.get('ERND') else order:
            E_ = V_([(o // H10.shape[1] + .5)*c10, (o % H10.shape[1] + .5)*c10])
            if not inb(E_, 90) or not free(Mk0, E_) or (os.environ.get('NOE') and not free(Pno, E_)): no('3e0'); continue  # NOE: ● 없는 다발이 가는 칸에 입구 두지 않음
            if dist(E_, sm) < 330 or dist(E_, pm) < 160 or dist(E_, RP) < 200 or dist(E_, l['ship']) < 300 or dist(E_, cc) < 120: no('3e1'); continue
            cap, _ = runs_near(Xb, Yb, E_, 20)
            if DBG: print('cap', round(float(cap.mean()), 2), H10.ravel()[o], flush=True)
            if cap[svb].mean() < float(os.environ.get('CAP', .25)): no('3e2'); continue  # 살아남은 길 중 몫
            Ein = E_; break
        if Ein is None: continue
        l3 = None
        for _ in range(30):
            ExA = V_([r.uniform(120, g.W - 120), r.uniform(120, g.H - 120)]); ExB = V_([r.uniform(100, g.W - 100), r.uniform(100, g.H - 100)])
            if not (free(Mk, ExA) and free(Mk, ExB)) or dist(ExA, ExB) < 450 or min(dist(ExA, Ein), dist(ExB, Ein)) < 300 or min(dist(ExA, sm), dist(ExB, sm)) < 330 or min(dist(ExA, pm), dist(ExB, pm)) < 200 or dist(ExA, RP) < 200: no('3x0'); continue
            wo = [dict(p=rd(Ein), partner=1, alt=2, ph=int(r.integers(0, 240)), off=(0., 0.), off_b=(0., 0.)), dict(p=rd(ExA), partner=-1, exit=True), dict(p=rd(ExB), partner=-1, exit=True)]
            lx = copy.deepcopy(l2); lx['L3'] = dict(worm=wo)
            qa = g.go(lx, Xh, 3, 1100, trace=True); Xa, Ya = g.paths(qa); gA, kA = runs_near(Xa, Ya, ExA, 26); gB, _ = runs_near(Xa, Ya, ExB, 26)
            if gA.sum() < 25 or gB.sum() < 10: no('3x1'); continue
            iA = np.nonzero(gA)[0]; life = np.where(qa['res'][iA] == 0, 10**4, qa['fr'][iA] - kA[iA])
            if (life > 200).mean() < .25: no('3x2'); continue  # 출구 뒤 200f 넘게 살아야(거성·TGF·Goal 자리)
            l3 = lx; break
        if l3 is None: continue
        if DBG: print('worm ok', len(iA), flush=True)
        # 청색 거성: 출구 A 길 곁 — 출구 뒤 200f 살아남음 >= 20%
        jA = iA[int(np.argmax(life))]; eA = int(np.sum(~np.isnan(Xa[:, jA]))) - 2; kA0 = int(kA[jA]); XA = [x[iA] for x in Xh]
        ks3 = [k for k in range(kA0 + 20, min(eA, kA0 + 160)) if inb((Xa[k, jA], Ya[k, jA]), 100)]; l4 = None
        for _ in range(60 if ks3 and not l.get('sun') else 0):
            k3 = int(r.choice(ks3)); hh = math.atan2(Ya[k3, jA] - Ya[k3 - 2, jA], Xa[k3, jA] - Xa[k3 - 2, jA]); s_ = r.choice([-1, 1])*r.uniform(*[float(v) for v in os.environ.get("GD3", "300,650").split(",")])
            sp = V_([Xa[k3, jA], Ya[k3, jA]]) + s_*V_([-math.sin(hh), math.cos(hh)])
            if not (130 < sp[0] < g.W - 130 and 130 < sp[1] < g.H - 130) or dist(sp, l['ship']) < 400 or dist(sp, cc) < 250 or dist(sp, sm) < 450 or dist(sp, pm) < 300 or dist(sp, RP) < 200 or min(dist(sp, ExA), dist(sp, Ein)) < 200 or not free(Mk, sp): no('3s1'); continue
            pre_d = min(float(np.nanmin(np.hypot(Xa[:int(kA[a]), a] - sp[0], Ya[:int(kA[a]), a] - sp[1]))) for a in iA[:20])
            if pre_d < float(os.environ.get('GPRE', 480)): no('3sp'); continue  # 웜홀 앞 길은 거성 영향권(476) 밖
            ly = copy.deepcopy(l3); ly['L3']['sun'] = [dict(p=rd(sp), strong=True, phase=round(float(r.uniform(0, 4)), 2))]
            a1 = g.go(ly, XA, 3, 1100); s1 = float(((a1['res'] == 0) | (a1['fr'] - kA[iA] > 200)).mean())
            if DBG:
                qq = g.go(ly, XA, 3, 1100, trace=True); gg, _ = runs_near(*g.paths(qq), ExA, 26); print('s1', round(s1, 2), 'reachA', round(float(gg.mean()), 2), 'codes', np.unique(qq['res'], return_counts=True), 'd_sp_path', int(np.nanmin(np.hypot(Xa[:, jA] - sp[0], Ya[:, jA] - sp[1]))), flush=True)
            if s1 < .2: no('3s2'); continue
            l4 = ly; break
        if l.get('sun'): l4 = l3; k3 = kA0 + 10; sp = V_(l['sun'][0]['p'])  # 거성이 바탕에 있음(셋째 바퀴 GIANT=2) — 놓지 않음
        if l4 is None: continue
        qs = g.go(l4, XA, 3, 1100, trace=True); Xs, Ys = g.paths(qs); js = int(np.argmax(np.sum(~np.isnan(Xs), 0))); es = int(np.sum(~np.isnan(Xs[:, js]))) - 2
        ks4 = [k for k in range(k3 + 10, min(es, k3 + 160)) if inb((Xs[k, js], Ys[k, js]), 110)]
        if not ks4 and not os.environ.get('NOTGF'): no('3t0'); continue
        if os.environ.get('NOTGF'): ks4 = ks4 or [k3]  # 다섯째 바퀴(INBOX 22:45 (C)): 강화 TGF 뺌
        k4 = int(r.choice(ks4)); hh = math.atan2(Ys[k4, js] - Ys[k4 - 2, js], Xs[k4, js] - Xs[k4 - 2, js]); tp = V_([Xs[k4, js], Ys[k4, js]]) + r.choice([-1, 1])*r.uniform(70, 130)*V_([-math.sin(hh), math.cos(hh)])
        if not os.environ.get('NOTGF') and (not inb(tp, 80) or dist(tp, sp) < 260 or dist(tp, cc) < 150 or dist(tp, RP) < 150 or dist(tp, sm) < 300 or dist(tp, pm) < 250 or min(dist(tp, ExA), dist(tp, ExB), dist(tp, Ein)) < 120 or not free(Mk, tp)): no('3t1'); continue
        if os.environ.get('NOTGF'): tp = V_([-9999., -9999.])
        l5 = copy.deepcopy(l4); l5['L3']['planets'] = [] if os.environ.get('NOTGF') else [dict(p=rd(tp), cls=0, ab='tgf', strong=True, phase=round(float(r.uniform(0, 4)), 3))]
        # Goal: 온전한 다발만 가는 칸
        qp = g.go(l5, X, 3, 1100, trace=True); Xp, Yp = g.paths(qp); _, kB = runs_near(Xp, Yp, ExB, 26); okB = kB > 10**5
        okA, _ = runs_near(Xp, Yp, ExA, 26); okA &= okB  # Goal 칸 = 출구 A로 나온 길만 가는 칸(웜홀 없이 0이 되게)
        BT = float(os.environ.get('BT', .002)); Dp = g.dens(Xp[:, okA], Yp[:, okA]).mean(0); Dp0 = Dp.copy(); Bad = g.dens(Xp[:, ~okA], Yp[:, ~okA]).any(0)
        NONEC = os.environ.get('NONEC')  # 다섯째 바퀴(22:45): 필요성 거름은 참고만 — Goal 칸·격자에서 안 거름
        if NONEC: Dn = Dnb = Dnw = np.zeros_like(Dp)
        else:
            Dn = g.dens(*g.paths(g.go(l5, X, 3, 1100, trace=True, elA=None))).mean(0)  # ● 없는 다발 밀도
            Dnb = g.dens(*g.paths(g.go(l5, X, 3, 1100, trace=True, elB=None))).mean(0); Dnw = g.dens(*g.paths(g.go(nowo(l5), X, 3, 1100, trace=True))).mean(0)
        if os.environ.get('GRAT'): Dp = Dp/(g.dil(Dn + Dnb + Dnw, int(os.environ.get('GDL', 0))) + float(os.environ.get('GRAT')))  # 넷째 바퀴: ●·▲·웜홀 없는 다발이 덜 가는 칸 먼저(비율 점수)
        else: Bad |= Dn > BT
        Bad |= (Dnb > BT) | (Dnw > BT)
        Bad |= g.dens(*g.paths(g.go(l5, [LW, 0, 0], 3, 1100, trace=True))).any(0)  # 거름 BT 넘는 칸만 — '● 없이·▲ 없이 0'은 격자로 끝에 다시 잼
        cs = [(Dp[a, b], ((a + .5)*40, (b + .5)*40)) for a in range(Dp.shape[0]) for b in range(Dp.shape[1])
              if Dp0[a, b] > .002 and not Bad[a, b] and not Mk[a, b] and inb(((a + .5)*40, (b + .5)*40), 70)]
        cs = [z for z in cs if min(dist(z[1], ExA), dist(z[1], ExB), dist(z[1], Ein)) > 140 and dist(z[1], sp) > 200 and dist(z[1], tp) > 120 and dist(z[1], sm) > 300]
        if DBG: print('goal cells', len(cs), flush=True)
        if not cs: no('3g0'); continue
        cs.sort(key=lambda z: -z[0]); best = None
        for _, G in cs[:int(os.environ.get('NG', 8))]:
            l6 = dict(copy.deepcopy(l5), G=rd(G)); Gw = grid3(l6, Am); w = float(Gw.any(axis=(1, 2)).mean())
            if g.wd(w) <= .03 and not os.environ.get('NONEC'):
                n_a = int(grid3(l6, Am, elA=None).sum()); n_b = int(grid3(l6, Am, elB=None).sum()); n_w = int(grid3(nowo(l6), Am).sum())
                if DBG: print('w3', round(w, 3), 'noA', n_a, 'noB', n_b, 'noW', n_w, flush=True)
                if os.environ.get('NM') and n_a + n_b + n_w <= 60:  # 넷째 바퀴: 거의 선 후보 저장(뒤에 손으로 다듬기)
                    NMS.append(dict(copy.deepcopy(l6), _nm=[round(w, 3), n_a, n_b, n_w, Am])); json.dump(NMS, open(os.path.join(g.DIR, os.environ['NM']), 'w'), indent=0)
                if (n_a or n_b or n_w) and n_a + n_b + n_w <= int(os.environ.get('NUD', 0)):  # 넷째 바퀴: 거의 선 후보는 Goal을 10px 걸음으로 흔듦
                    bb = None
                    for dx in range(-30, 31, 10):
                        for dy in range(-30, 31, 10):
                            l7 = dict(copy.deepcopy(l5), G=rd((G[0] + dx, G[1] + dy))); w7 = float(grid3(l7, Am).any(axis=(1, 2)).mean())
                            if g.wd(w7) > .03: continue
                            m7 = int(grid3(l7, Am, elA=None).sum()) + int(grid3(l7, Am, elB=None).sum()) + int(grid3(nowo(l7), Am).sum())
                            if m7 == 0 and (bb is None or g.wd(w7) < bb[0]): bb = (g.wd(w7), l7, w7)
                    if DBG: print('nudge', None if bb is None else (round(bb[2], 3), bb[1]['G']), flush=True)
                    if bb: l6, w, n_a, n_b, n_w = bb[1], bb[2], 0, 0, 0
                if n_a or n_b or n_w: no('3g9'); continue
            if DBG: print('w3', round(w, 3), G, flush=True)
            d = g.wd(w)
            if best is None or d < best[0]: best = (d, l6, w)
            if d == 0: break
        if best and best[0] <= .03: return best[1], best[2], Am
        no('3w')
    return None
def recheck12(l):  # 층 1(L 1f)·층 2(거친)·방치 다시 — L3 요소가 모든 층에 있음
    wf = g.sweep(l, Ls=g.L1)['res'] == 17; w1 = g.window(wf); b1 = g.bands(wf)
    G = g.grid2(l, sL=8, sA=8, sN=4); w2 = float(G.any(axis=(1, 2)).mean()); n0 = int(g.grid2(l, sL=8, sA=8, sN=4, elA=None).sum())
    idle = int((g.sweep(l, 2, 1400, Ls=g.L1)['res'] == 17).sum()); return round(w1, 3), b1[:3], round(w2, 3), n0, idle
if __name__ == '__main__':
    fn, idx, seed, secs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4])
    l = json.load(open(fn))[idx]; r = np.random.default_rng(seed); t0 = time.time(); out = []; Mk0 = mask_win12(l, 0); Mk = g.dil(Mk0.astype(int), 1) > 0
    print('mask cells', int(Mk.sum()), 'of', Mk.size, flush=True)
    while time.time() - t0 < secs:
        res = st3(r, l, Mk, Mk0)
        if not res: continue
        l6, w, Am = res; rc = recheck12(l6)
        print('L3 cand', round(w, 3), 'recheck', rc, flush=True)
        if os.environ.get('KEEP'): KP.append(dict(l6, _i=dict(l.get('_i', {}), w3=round(w, 3), Am=Am, rc=rc))); json.dump(KP, open(os.path.join(g.DIR, os.environ['KEEP']), 'w'), indent=0)
        if not (g.HLO - .01 <= rc[0] <= g.HHI + .01 and rc[1] and rc[1][0] >= 6 and g.wd(rc[2]) <= .03 and (rc[3] == 0 or os.environ.get('NONEC')) and rc[4] == 0): no('3rc'); continue
        l6['_i'] = dict(l.get('_i', {}), w3=round(w, 3), Am=Am, rc=rc); out.append(l6); print('L3 ok', round(w, 3), 'G', l6['G'], 'L3', l6['L3'], 'EB', l6['EB'], flush=True)
        json.dump(out, open(os.path.join(g.DIR, f't158d_l3_{seed}.json'), 'w'), indent=0)
    print('found', len(out), 'FAIL', {k: v for k, v in sorted(FAIL.items(), key=lambda x: -x[1]) if k.startswith('3')})
