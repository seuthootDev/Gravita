# T128e Stage 90 피날레(블랙홀 휘돌기 + 블루 제트) 탐색. 진입 원 E(r 60)에 들어온 순간 상태 표본 → 입력 없이 Goal 비율.
# 사용: python t128efin.py states | search <seed> <초>
import sys, json, time, numpy as np
import sim33, t128e_lay as Y

WB = Y.WB


def states(k=200, seed=0):
    lay = Y.main2(0, G=Y.E, wb=(0, 0, 1152, 648)); F = int(round(Y.FUEL*60))
    AA, NN = [g.ravel() for g in np.meshgrid(np.arange(0, 121, 3), np.arange(1, F+1), indexing='ij')]
    o = sim33.run(lay, AA, AA+NN, maxf=900, trace=True); tr = o['tr']; w = np.where(o['res'] == 1)[0]
    xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr]); vx = np.array([t[2] for t in tr]); vy = np.array([t[3] for t in tr])
    out = []
    for i in w:
        d = np.hypot(xs[:, i]-Y.E[0], ys[:, i]-Y.E[1]); j = int(np.argmax(d < Y.FIN_R))
        out.append((xs[j, i], ys[j, i], vx[j, i], vy[j, i]))
    out = np.array(out); rng = np.random.default_rng(seed)
    return out[rng.choice(len(out), min(k, len(out)), replace=False)]


def wins(k=120, seed=0):
    """본 맵 2 퍼즐 WIN 입력 (A, N) 표본 — 진입 원까지 같은 길."""
    lay = Y.main2(0, G=Y.E, wb=(0, 0, 1152, 648)); F = int(round(Y.FUEL*60))
    AA, NN = [g.ravel() for g in np.meshgrid(np.arange(0, 121, 3), np.arange(1, F+1), indexing='ij')]
    o = sim33.run(lay, AA, AA+NN, maxf=900); w = np.where(o['res'] == 1)[0]
    rng = np.random.default_rng(seed); w = rng.choice(w, min(k, len(w)), replace=False)
    return AA[w], NN[w]


def check(fl, S, maxf=1500, **kw):
    """S = (A, N) — 진입 뒤 손 안 댐(추진은 A..A+N 그대로, 진입 전에 끝남)."""
    lay = Y.main2(0, wb=WB); lay['planets'] = lay['planets'] + fl['planets']; lay['bh'] = lay['bh'] + fl['bh']; lay['G'] = fl['G']
    lay['fin'] = dict(p=Y.E, r=Y.FIN_R, vmax=900.0); lay.update(kw)
    A, N = S; o = sim33.run(lay, A, A+N, maxf=maxf)
    res = o['res']; return float((res == 1).mean()), np.bincount(res, minlength=18)


def rand_fin(rng):
    bh = (float(rng.uniform(1100, 1550)), float(rng.uniform(140, 620)))
    n = int(rng.choice([1, 2])); pl = []
    for _ in range(n):
        pl.append(dict(p=(float(rng.uniform(1050, 1800)), float(rng.uniform(100, 680))), cls=0, ab='blue', dir=float(rng.uniform(-180, 180))))
    G = (float(rng.uniform(1350, 1860)), float(rng.uniform(90, 680)))
    pts = [np.array(bh)] + [np.array(p['p']) for p in pl] + [np.array(G)]
    if np.hypot(bh[0]-Y.E[0], bh[1]-Y.E[1]) < 330: return None
    if min(np.hypot(*(pts[i]-pts[j])) for i in range(len(pts)) for j in range(i+1, len(pts))) < 150: return None
    if any(np.hypot(p['p'][0]-Y.E[0], p['p'][1]-Y.E[1]) < 250 for p in pl): return None
    return dict(bh=[bh], planets=pl, G=G)


def search(seed, secs):
    S = wins(60)
    rng = np.random.default_rng(seed); t0 = time.time(); best = 0
    while time.time() - t0 < secs:
        fl = rand_fin(rng)
        if fl is None: continue
        f, bc = check(fl, S)
        if f < 0.85 or f < best - 0.05: continue
        f0, _ = check(dict(fl, bh=[]), S); f1, _ = check(dict(fl, planets=[]), S)
        if f0 > 0.5 or f1 > 0.5: continue   # 블랙홀·제트 둘 다 빼면 달라져야
        best = max(best, f); print('%.2f bh0 %.2f jet0 %.2f' % (f, f0, f1), json.dumps(fl), bc.tolist(), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'states':
        S = states(); np.save('../../_tmp/_fin_states.npy', S)
        sp = np.hypot(S[:, 2], S[:, 3]); an = np.degrees(np.arctan2(S[:, 3], S[:, 2]))
        print(len(S), 'pos x', S[:, 0].min(), S[:, 0].max(), 'y', S[:, 1].min(), S[:, 1].max(), 'speed', sp.min(), sp.max(), 'ang', an.min(), an.max())
    if a[0] == 'search': search(int(a[1]), float(a[2]))


CB = 24; GX, GY = 80, 32


def visit(fl, S, maxf=1500, **kw):
    """런마다 지난 큰 맵 칸(진입 뒤, 실패 전) → [n, GX, GY] bool, 결과."""
    lay = Y.main2(0, wb=WB); lay['planets'] = lay['planets'] + fl['planets']; lay['bh'] = lay['bh'] + fl['bh']; lay['G'] = None
    lay['fin'] = dict(p=Y.E, r=Y.FIN_R, vmax=900.0); lay.update(kw)
    A, N = S; o = sim33.run(lay, A, A+N, maxf=maxf, trace=True); tr = o['tr']
    xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr]); n = len(A); T = len(tr)
    fr = np.where(o['fr'] > 0, o['fr'], T)
    m = np.zeros((n, GX, GY), bool)
    for e in range(n):
        k = np.arange(min(fr[e], T)); x = xs[k, e]; y = ys[k, e]; s_ = (x > Y.E[0] + 150) & (x < 1920) & (y >= 0) & (y < 756)
        m[e, (x[s_]//CB).astype(int), (y[s_]//CB).astype(int)] = True
    d = m.copy(); d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]; m2 = d.copy(); d[:, :, 1:] |= m2[:, :, :-1]; d[:, :, :-1] |= m2[:, :, 1:]
    return d, o


def rand_stage(rng):
    bh = (float(rng.uniform(1080, 1500)), float(rng.uniform(120, 640)))
    n = int(rng.choice([1, 2])); pl = []
    for _ in range(n):
        pl.append(dict(p=(float(rng.uniform(1050, 1800)), float(rng.uniform(100, 680))), cls=0, ab='blue', dir=float(rng.uniform(-180, 180))))
    pts = [np.array(bh)] + [np.array(p['p']) for p in pl]
    if np.hypot(bh[0]-Y.E[0], bh[1]-Y.E[1]) < 300: return None
    if min(np.hypot(*(pts[i]-pts[j])) for i in range(len(pts)) for j in range(i+1, len(pts))) < 170: return None
    if any(np.hypot(p['p'][0]-Y.E[0], p['p'][1]-Y.E[1]) < 250 for p in pl): return None
    return dict(bh=[bh], planets=pl)


def search2(seed, secs):
    S = wins(48)
    X, Yc = np.meshgrid((np.arange(GX)+.5)*CB, (np.arange(GY)+.5)*CB, indexing='ij')
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        fl = rand_stage(rng)
        if fl is None: continue
        k += 1
        d, o = visit(fl, S)
        if (o['jet_f'] > 0).mean() < 0.9: continue
        fr = d.mean(0)
        ok = (fr >= 0.95) & (X > 1250) & (X < 1880) & (Yc > 60) & (Yc < 700)
        for q in fl['bh'] + [p['p'] for p in fl['planets']]: ok &= np.hypot(X-q[0], Yc-q[1]) > 110
        if not ok.any(): continue
        d0 = visit(dict(fl, bh=[]), S)[0].mean(0); d1 = visit(dict(fl, planets=[]), S)[0].mean(0)
        ok &= (d0 < 0.3) & (d1 < 0.3)
        if not ok.any(): continue
        sc = np.where(ok, np.hypot(X-Y.E[0], Yc-Y.E[1]), 0); i = np.unravel_index(np.argmax(sc), sc.shape)
        G = (float(X[i]), float(Yc[i]))
        f, bc = check(dict(fl, G=G), S)
        print('%.2f' % f, json.dumps(dict(fl, G=G)), bc.tolist(), flush=True)
    print('tried', k)


if __name__ == '__main__' and sys.argv[1] == 'search2': search2(int(sys.argv[2]), float(sys.argv[3]))


def search3(seed, secs):
    """블랙홀 먼저(휘돌기 ≥ 90°) → 휜 길 위 점에 블루 빔을 비스듬히 → Goal = 거의 모든 런이 지난 칸."""
    S = wins(48)
    X, Yc = np.meshgrid((np.arange(GX)+.5)*CB, (np.arange(GY)+.5)*CB, indexing='ij')
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        bh = (float(rng.uniform(1050, 1450)), float(rng.uniform(120, 640)))
        if np.hypot(bh[0]-Y.E[0], bh[1]-Y.E[1]) < 280: continue
        k += 1
        lay = Y.main2(0, wb=WB); lay['bh'] = lay['bh'] + [bh]; lay['G'] = None; lay['fin'] = dict(p=Y.E, r=Y.FIN_R, vmax=900.0)
        A, N = S; o = sim33.run(lay, A, A+N, maxf=1500, trace=True); tr = o['tr']
        xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr]); vx = np.array([t[2] for t in tr]); vy = np.array([t[3] for t in tr])
        e = 0; dd = np.hypot(xs[:, e]-bh[0], ys[:, e]-bh[1]); j0 = int(np.argmin(dd))
        if dd[j0] < 60: continue
        h0 = np.degrees(np.arctan2(vy[j0-80 if j0 > 80 else 0, e], vx[j0-80 if j0 > 80 else 0, e]))
        for dt in (40, 70, 100):
            j = j0 + dt
            if j >= len(tr) - 50 or (o['fr'][e] and j >= o['fr'][e]): continue
            h = np.degrees(np.arctan2(vy[j, e], vx[j, e])); turn = abs((h - h0 + 180) % 360 - 180)
            if turn < 80: continue
            P = np.array([xs[j, e], ys[j, e]])
            for _ in range(6):
                da = float(rng.choice([-1, 1])*rng.uniform(20, 60)); dr = h + da; u = np.array([np.cos(np.radians(dr)), np.sin(np.radians(dr))])
                c = P - u*rng.uniform(60, 100) + np.array([-u[1], u[0]])*rng.uniform(-8, 8)
                if not (60 < c[0] < 1860 and 60 < c[1] < 700): continue
                pl = [dict(p=(float(c[0]), float(c[1])), cls=0, ab='blue', dir=float(dr))]
                fl = dict(bh=[bh], planets=pl)
                d, o2 = visit(fl, S)
                if (o2['jet_f'] > 0).mean() < 0.9: continue
                fr = d.mean(0)
                ok = (fr >= 0.95) & (X > 1200) & (X < 1880) & (Yc > 60) & (Yc < 700)
                ok &= np.hypot(X-bh[0], Yc-bh[1]) > 110; ok &= np.hypot(X-c[0], Yc-c[1]) > 90
                if not ok.any(): continue
                d0 = visit(dict(fl, bh=[]), S)[0].mean(0); d1 = visit(dict(fl, planets=[]), S)[0].mean(0)
                ok &= (d0 < 0.3) & (d1 < 0.3)
                if not ok.any(): continue
                sc = np.where(ok, np.hypot(X-c[0], Yc-c[1]), 0); i = np.unravel_index(np.argmax(sc), sc.shape)
                G = (float(X[i]), float(Yc[i]))
                f, bc = check(dict(fl, G=G), S)
                print('%.2f turn %d' % (f, turn), json.dumps(dict(fl, G=G)), bc.tolist(), flush=True)
    print('tried', k)


if __name__ == '__main__' and sys.argv[1] == 'search3': search3(int(sys.argv[2]), float(sys.argv[3]))


def search4(seed, secs):
    """블랙홀 = 렌즈(휜 다발이 모이는 칸 P) → P에 블루 빔(비스듬히) → Goal = 거의 모든 런이 지난 칸(빔·블랙홀 없으면 안 지남)."""
    S = wins(48); A, N = S
    X, Yc = np.meshgrid((np.arange(GX)+.5)*CB, (np.arange(GY)+.5)*CB, indexing='ij')
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        bh = (float(rng.uniform(1000, 1500)), float(rng.uniform(80, 700)))
        if np.hypot(bh[0]-Y.E[0], bh[1]-Y.E[1]) < 250: continue
        k += 1
        fl0 = dict(bh=[bh], planets=[])
        d, o = visit(fl0, S)
        fr = d.mean(0)
        ok = (fr >= 0.95) & (np.hypot(X-bh[0], Yc-bh[1]) > 120) & (np.hypot(X-Y.E[0], Yc-Y.E[1]) > 300) & (X < 1800) & (Yc > 70) & (Yc < 690)
        if not ok.any(): continue
        dn = visit(dict(bh=[], planets=[]), S)[0].mean(0); ok &= dn < 0.3
        if not ok.any(): continue
        sc = np.where(ok, np.hypot(X-Y.E[0], Yc-Y.E[1]), 0); i = np.unravel_index(np.argmax(sc), sc.shape); P = np.array([X[i], Yc[i]])
        lay = Y.main2(0, wb=WB); lay['bh'] = lay['bh'] + [bh]; lay['G'] = None; lay['fin'] = dict(p=Y.E, r=Y.FIN_R, vmax=900.0)
        o = sim33.run(lay, A[:1], A[:1]+N[:1], maxf=1500, trace=True); tr = o['tr']
        xs = np.array([t[0][0] for t in tr]); ys = np.array([t[1][0] for t in tr])
        j = int(np.argmin(np.hypot(xs-P[0], ys-P[1]))); h = np.degrees(np.arctan2(tr[j][3][0], tr[j][2][0])); P = np.array([xs[j], ys[j]])
        print('lens', json.dumps(dict(bh=bh, P=P.tolist(), h=h)), flush=True)
        for _ in range(12):
            da = float(rng.choice([-1, 1])*rng.uniform(25, 75)); dr = h + da; u = np.array([np.cos(np.radians(dr)), np.sin(np.radians(dr))])
            c = P - u*rng.uniform(55, 95) + np.array([-u[1], u[0]])*rng.uniform(-8, 8)
            if not (60 < c[0] < 1860 and 60 < c[1] < 700) or np.hypot(c[0]-bh[0], c[1]-bh[1]) < 200: continue
            fl = dict(bh=[bh], planets=[dict(p=(float(c[0]), float(c[1])), cls=0, ab='blue', dir=float(dr))])
            d, o2 = visit(fl, S)
            C6[2] += 1; C6[5] = max(C6[5], (o2['jet_f'] > 0).mean())
            if (o2['jet_f'] > 0).mean() < 0.9: continue
            C6[3] += 1
            fr = d.mean(0); C6[6] = max(C6[6], fr.max())
            ok = (fr >= 0.95) & (X > 1150) & (X < 1880) & (Yc > 60) & (Yc < 700)
            ok &= np.hypot(X-bh[0], Yc-bh[1]) > 110; ok &= np.hypot(X-c[0], Yc-c[1]) > 90; ok &= np.hypot(X-P[0], Yc-P[1]) > 150
            if not ok.any(): continue
            d1 = visit(dict(fl, planets=[]), S)[0].mean(0); ok &= (d1 < 0.3) & (dn < 0.3)
            if not ok.any(): continue
            sc = np.where(ok, np.hypot(X-c[0], Yc-c[1]), 0); i = np.unravel_index(np.argmax(sc), sc.shape)
            G = (float(X[i]), float(Yc[i]))
            f, bc = check(dict(fl, G=G), S)
            print('%.2f' % f, json.dumps(dict(fl, G=G)), bc.tolist(), flush=True)
    print('tried', k)


if __name__ == '__main__' and sys.argv[1] == 'search4': search4(int(sys.argv[2]), float(sys.argv[3]))


def search5(seed, secs):
    """진입 직후 다발이 좁을 때 블루 빔을 가로로(옆으로 밀어 꺾음) → 블랙홀 렌즈 → Goal."""
    S = wins(48); A, N = S
    X, Yc = np.meshgrid((np.arange(GX)+.5)*CB, (np.arange(GY)+.5)*CB, indexing='ij')
    dn = visit(dict(bh=[], planets=[]), S)[0].mean(0)
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    h0 = 8.0; u0 = np.array([np.cos(np.radians(h0)), np.sin(np.radians(h0))]); n0 = np.array([-u0[1], u0[0]])
    while time.time() - t0 < secs:
        s = rng.choice([-1, 1]); c = np.array(Y.E) + u0*rng.uniform(230, 380) + n0*s*rng.uniform(60, 105)
        dr = h0 - s*90 + rng.uniform(-35, 35)
        jet = dict(p=(float(c[0]), float(c[1])), cls=0, ab='blue', dir=float(dr))
        d, o = visit(dict(bh=[], planets=[jet]), S)
        if (o['jet_f'] > 0).mean() < 0.95: continue
        dj = d.mean(0)
        for _ in range(8):
            bh = (float(rng.uniform(1100, 1650)), float(rng.uniform(80, 700)))
            if np.hypot(bh[0]-c[0], bh[1]-c[1]) < 230 or np.hypot(bh[0]-Y.E[0], bh[1]-Y.E[1]) < 300: continue
            k += 1
            fl = dict(bh=[bh], planets=[jet])
            d, o2 = visit(fl, S); fr = d.mean(0)
            ok = (fr >= 0.95) & (X > 1250) & (X < 1880) & (Yc > 60) & (Yc < 700) & (dn < 0.3) & (dj < 0.3)
            ok &= np.hypot(X-bh[0], Yc-bh[1]) > 110; ok &= np.hypot(X-c[0], Yc-c[1]) > 150
            if not ok.any(): continue
            db = visit(dict(fl, planets=[]), S)[0].mean(0); ok &= db < 0.3
            if not ok.any(): continue
            sc = np.where(ok, np.hypot(X-bh[0], Yc-bh[1]), 0); i = np.unravel_index(np.argmax(sc), sc.shape)
            G = (float(X[i]), float(Yc[i]))
            f, bc = check(dict(fl, G=G), S)
            print('%.2f' % f, json.dumps(dict(fl, G=G)), bc.tolist(), flush=True)
    print('tried', k)


if __name__ == '__main__' and sys.argv[1] == 'search5': search5(int(sys.argv[2]), float(sys.argv[3]))


def traces(fl, S, maxf=1500):
    lay = Y.main2(0, wb=WB); lay['planets'] = lay['planets'] + fl['planets']; lay['bh'] = lay['bh'] + fl['bh']; lay['G'] = None
    lay['fin'] = dict(p=Y.E, r=Y.FIN_R, vmax=900.0)
    A, N = S; o = sim33.run(lay, A, A+N, maxf=maxf, trace=True); tr = o['tr']
    xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr]); T = len(tr)
    fr = np.where(o['fr'] > 0, o['fr'], T); alive = np.arange(T)[:, None] < fr[None, :]
    xs = np.where(alive, xs, 1e9); ys = np.where(alive, ys, 1e9)
    return xs, ys, o


def search6(seed, secs):
    S = wins(48)
    X, Yc = np.meshgrid((np.arange(GX)+.5)*CB, (np.arange(GY)+.5)*CB, indexing='ij')
    dn = visit(dict(bh=[], planets=[]), S)[0].mean(0)
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        bh = (float(rng.uniform(1000, 1500)), float(rng.uniform(80, 700)))
        if np.hypot(bh[0]-Y.E[0], bh[1]-Y.E[1]) < 250: continue
        k += 1
        xs, ys, o = traces(dict(bh=[bh], planets=[]), S)
        best = None
        for px in range(1000, 1800, 24):
            for py in range(80, 700, 24):
                if np.hypot(px-bh[0], py-bh[1]) < 150: continue
                dm = np.hypot(xs-px, ys-py).min(0)
                sp = np.sort(dm)[int(0.95*len(dm))-1]
                if best is None or sp < best[0]: best = (sp, px, py)
        C6[0] += 1
        if best[0] > 45: continue
        C6[1] += 1
        P = np.array(best[1:], float)
        dm = np.hypot(xs-P[0], ys-P[1]); jj = dm.argmin(0)
        e = int(np.argmin(dm.min(0))); j = jj[e]; h = float(np.degrees(np.arctan2(ys[j+3, e]-ys[j-3, e], xs[j+3, e]-xs[j-3, e])))
        for _ in range(10):
            s = rng.choice([-1, 1]); dr = h + s*rng.uniform(65, 115); u = np.array([np.cos(np.radians(dr)), np.sin(np.radians(dr))])
            c = P - u*rng.uniform(70, 90)
            if not (60 < c[0] < 1860 and 60 < c[1] < 700) or np.hypot(c[0]-bh[0], c[1]-bh[1]) < 200: continue
            fl = dict(bh=[bh], planets=[dict(p=(float(c[0]), float(c[1])), cls=0, ab='blue', dir=float(dr))])
            d, o2 = visit(fl, S)
            C6[2] += 1; C6[5] = max(C6[5], (o2['jet_f'] > 0).mean())
            if (o2['jet_f'] > 0).mean() < 0.9: continue
            C6[3] += 1
            fr = d.mean(0); C6[6] = max(C6[6], fr.max())
            ok = (fr >= 0.9) & (X > 1000) & (X < 1880) & (Yc > 60) & (Yc < 700) & (dn < 0.3)
            ok &= np.hypot(X-bh[0], Yc-bh[1]) > 110; ok &= np.hypot(X-c[0], Yc-c[1]) > 75; ok &= np.hypot(X-P[0], Yc-P[1]) > 60
            if not ok.any(): continue
            C6[4] += 1
            d1 = visit(dict(fl, planets=[]), S)[0].mean(0); ok &= d1 < 0.5
            if not ok.any(): continue
            sc = np.where(ok, np.hypot(X-c[0], Yc-c[1]), 0); i = np.unravel_index(np.argmax(sc), sc.shape)
            G = (float(X[i]), float(Yc[i]))
            f, bc = check(dict(fl, G=G), S)
            print('%.2f sp %.0f' % (f, best[0]), json.dumps(dict(fl, G=G)), bc.tolist(), flush=True)
    print('tried', k, C6)


C6 = [0]*7
if __name__ == '__main__' and sys.argv[1] == 'search6': search6(int(sys.argv[2]), float(sys.argv[3]))


def search7(seed, secs):
    """진입 원 바로 앞(다발 ±10px)에 블루 빔을 길 따라 비스듬히 → 블랙홀 렌즈 → Goal."""
    S = wins(48)
    X, Yc = np.meshgrid((np.arange(GX)+.5)*CB, (np.arange(GY)+.5)*CB, indexing='ij')
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0; C = [0]*4
    while time.time() - t0 < secs:
        P = np.array([rng.uniform(800, 850), rng.uniform(380, 400)]); s = rng.choice([-1, 1])
        dr = 10.0 + s*rng.uniform(15, 60); u = np.array([np.cos(np.radians(dr)), np.sin(np.radians(dr))])
        c = P - u*rng.uniform(85, 125)
        jet = dict(p=(float(c[0]), float(c[1])), cls=int(rng.choice([0, 1])), ab='blue', dir=float(dr))
        d, o = visit(dict(bh=[], planets=[jet]), S); C[0] += 1
        if (o['jet_f'] > 0).mean() < 0.9 or (o['res'] == 2).mean() > 0.05: continue
        C[1] += 1; dj = d.mean(0)
        for _ in range(10):
            bh = (float(rng.uniform(1000, 1700)), float(rng.uniform(80, 700)))
            if np.hypot(bh[0]-Y.E[0], bh[1]-Y.E[1]) < 280: continue
            k += 1
            fl = dict(bh=[bh], planets=[jet]); d, o2 = visit(fl, S); fr = d.mean(0)
            ok = (fr >= 0.92) & (X > 1100) & (X < 1880) & (Yc > 60) & (Yc < 700) & (dj < 0.5)
            ok &= np.hypot(X-bh[0], Yc-bh[1]) > 110
            if not ok.any(): continue
            C[2] += 1
            db = visit(dict(fl, planets=[]), S)[0].mean(0); ok &= db < 0.5
            if not ok.any(): continue
            C[3] += 1
            sc = np.where(ok, fr*1000 + np.hypot(X-bh[0], Yc-bh[1]), 0); i = np.unravel_index(np.argmax(sc), sc.shape)
            G = (float(X[i]), float(Yc[i]))
            f, bc = check(dict(fl, G=G), S)
            print('%.2f' % f, json.dumps(dict(fl, G=G)), bc.tolist(), flush=True)
    print('tried', k, C)


if __name__ == '__main__' and sys.argv[1] == 'search7': search7(int(sys.argv[2]), float(sys.argv[3]))


def wins_L(k=96, seed=0, Ls=(0, 6, 54, 60, 66, 72, 78, 84)):
    """실제 배치(제트 포함, 레이저 포함)의 퍼즐 WIN(진입 원 r44) 입력 (L, A, N) 표본."""
    F = int(round(Y.FUEL*60)); out = []
    AA, NN = [g.ravel() for g in np.meshgrid(np.arange(0, 151, 3), np.arange(1, F+1), indexing='ij')]
    for L in Ls:
        o = sim33.run(Y.main2(0, G=Y.E), L+AA, L+AA+NN, L=L, maxf=L+1200); w = np.where(o['res'] == 1)[0]
        out += [(L, AA[i], NN[i]) for i in w]
    rng = np.random.default_rng(seed); idx = rng.choice(len(out), min(k, len(out)), replace=False)
    return np.array([out[i] for i in idx])


def visitL(fl, S, maxf=1700):
    ds = []; js = []; rs = []
    for L in sorted(set(S[:, 0].tolist())):
        sel = S[S[:, 0] == L]
        lay = Y.main2(0, wb=WB); lay['planets'] = [p for p in lay['planets'] if p.get('ab') != 'blue'] + fl['planets']
        lay['bh'] = lay['bh'][:1] + fl['bh']; lay['G'] = fl.get('G')
        A = L + sel[:, 1]; B = A + sel[:, 2]
        o = sim33.run(lay, A, B, L=int(L), maxf=int(L)+maxf, trace=True); tr = o['tr']
        xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr]); T = len(tr)
        fr = np.where(o['fr'] > 0, o['fr'] - L, T)
        m = np.zeros((len(sel), GX, GY), bool)
        for e in range(len(sel)):
            kk = np.arange(min(fr[e], T)); x = xs[kk, e]; y = ys[kk, e]; s_ = (x > Y.E[0] + 150) & (x < 1920) & (y >= 0) & (y < 756)
            m[e, (x[s_]//CB).astype(int), (y[s_]//CB).astype(int)] = True
        d = m.copy(); d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]; m2 = d.copy(); d[:, :, 1:] |= m2[:, :, :-1]; d[:, :, :-1] |= m2[:, :, 1:]
        ds.append(d); rs.append(o['res'])
    return np.concatenate(ds), np.concatenate(rs)


def search8(seed, secs):
    S = wins_L(); jet = dict(Y.FIN['planets'][0])
    X, Yc = np.meshgrid((np.arange(GX)+.5)*CB, (np.arange(GY)+.5)*CB, indexing='ij')
    dj = None
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        bh = (float(rng.uniform(1000, 1750)), float(rng.uniform(80, 700)))
        if np.hypot(bh[0]-Y.E[0], bh[1]-Y.E[1]) < 310: continue
        k += 1
        fl = dict(bh=[bh], planets=[jet]); d, _ = visitL(fl, S); fr = d.mean(0)
        ok = (fr >= 0.92) & (X > 1050) & (X < 1880) & (Yc > 60) & (Yc < 700) & (np.hypot(X-bh[0], Yc-bh[1]) > 110)
        if not ok.any(): continue
        if dj is None: dj = visitL(dict(bh=[], planets=[jet]), S)[0].mean(0)
        db = visitL(dict(bh=[bh], planets=[]), S)[0].mean(0)
        ok &= (dj < 0.5) & (db < 0.5)
        if not ok.any(): continue
        sc = np.where(ok, fr*1000 + np.hypot(X-bh[0], Yc-bh[1]), 0); i = np.unravel_index(np.argmax(sc), sc.shape)
        G = (float(X[i]), float(Yc[i]))
        _, r = visitL(dict(fl, G=G), S)
        print('%.3f' % (r == 1).mean(), json.dumps(dict(fl, G=G)), np.bincount(r, minlength=8)[:8].tolist(), flush=True)
    print('tried', k)


if __name__ == '__main__' and sys.argv[1] == 'search8': search8(int(sys.argv[2]), float(sys.argv[3]))
