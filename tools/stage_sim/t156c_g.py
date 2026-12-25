# T156c Stage 143 "큰 링 전에 원반 틈으로": 거대 플레어 링 박자 출발 → 밀기 1(확산 봉인탄 터질 원 밖) → 급유선 캡슐 → 역중력건이 뒤집은 행성 M
#  → 밀기 2 → 강화 TGF 곁 → 초대질량 블랙홀 강착원반 틈 → 불안정 웜홀(출구 A 뒤 Goal). t152h_g 틀(통과 지도 Goal·캡슐 필요 nd2).
# planets = [거대 플레어, M, 강화 TGF], turret = [급유선, 확산 봉인탄, 역중력건], smbh = [초대질량], worm = [입구, A, B]. S = [L, a1, N1, g, N2].
# python t156c_g.py gen <seed> <secs> | opt <seed> <secs> <in.json..>  → t156c_p_<seed>.json / t156c_o<seed>.json
import sys, os, json, time, math, copy, numpy as np, t152c_g as g, t156c_fast as F
from t152c_g import rd, u, inb, no, tk, dist, side, FAIL, V_, alive
W, H = 1600, 756; MF = 1000; PER = F.PER; FM, PM, TG = 0, 1, 2; TK, BU, GN = 0, 1, 2; M = F.M
def go(l, X, maxf=MF, **kw): return F.run(l, *X, maxf=maxf, **kw)
g.go = go; g.W, g.H = W, H; g.PER = PER; g.MF = MF
xy = g.xy
def hd(T, k): return math.degrees(math.atan2(T[k, 3], T[k, 2]))
def hit_h(reach):
    a = 0
    while M.TU_BODY + M.SHELL_SPEED*a/60 <= reach: a += 1
    return M.SHELL_WARN + a
def runs(m):
    n = len(m); best = (0, -1)
    for i in range(n):
        if m[i] and not m[i-1]:
            j = i
            while m[j % n] and j - i < n: j += 1
            best = max(best, (j - i, (i + (j - i)//2) % n))
    return best[1], best[0]
def moved(l, l2, S, k, d=6):
    T1, T2 = xy(l, S)[1], xy(l2, S)[1]; k = min(k, len(T1) - 1, len(T2) - 1); return float(np.hypot(*(T1[k, :2] - T2[k, :2]))) > d
def S1(c): return [[s_] for s_ in c['S']]
def st0(r, c):
    U = r.uniform
    l = dict(ship=rd((U(80, 130), U(180, 580))), v0=rd(U(200, 270)*u(U(-25, 25))), wb=(0, 0, W, H), fuel=round(U(.5, .65), 2), margin=160., vmax=float(round(U(420, 480))),
             planets=[], turret=[], smbh=[], worm=[]); t = tk(l)
    return dict(l=l, S=[int(U(0, PER)), int(U(10, 45)), int(U(*[float(x) for x in os.environ.get('N1R', '.85,1.0').split(',')])*t), 600, 0])
def st_fm(r, c):  # 거대 플레어 마그네타: 출발 직선 곁(영역 밖, 링이 쓸음) — 기본 L은 거대 링 안 맞는 무리 가운데
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); ks = [k for k in range(8, min(len(T) - 2, S[1] + S[2] + 20)) if inb(T[k], 60)]
    if not ks: return no('fm0')
    k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(120, 190))
    if not inb(p, 55) or dist(p, l['ship']) < 140: return no('fm1')
    l['planets'].append(dict(p=rd(p), cls=0, ab='magnetar', strong=True, spin=int(r.choice([-1, 1])), phase=round(float(r.integers(0, 900))/60, 3)))
    Ls = np.arange(0, PER, 6); hit = go(l, [Ls] + [np.full(len(Ls), v) for v in S[1:]], maxf=S[1] + S[2] + 120)['res']; hit = (hit == 20)
    fr = float(hit.mean())
    if not .12 <= fr <= .6: return no('fm2')
    cc, n = runs(~hit)
    if n < 6: return no('fm3')
    S[0] = int(Ls[cc]); q = go(l, S1(c))
    if not alive(q, S[1] + S[2] + 80): return no('fm4')
    c['k0'] = k; c['ffr'] = fr; return c
def st_bu(r, c):  # 확산 봉인탄: 기본 밀기 1이 끝날 무렵 길 앞 100~165px에서 터짐 — 밀기 1을 더 일찍·길게 하면 원 안에서 잠겨 잘림
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); b1 = S[1] + S[2]; L = S[0]
    for _ in range(12):
        tb = int(U(max(6, b1 - 12), b1 + 6))
        if tb >= len(T) - 3: no('bu0'); continue
        dd = np.hypot(*(T[:, :2] - T[tb, :2]).T); ka = [k for k in range(tb + 1, len(T) - 2) if 100 <= dd[k] <= 165]
        if not ka: no('bu0'); continue
        cc = T[ka[0] + int(U(0, min(len(ka), 15))), :2] + U(-25, 25)*u(hd(T, tb) + 90); d = U(170, 300); p = cc + d*u(hd(T, tb) + r.choice([-1, 1])*U(50, 140))
        if not inb(p, 25) or dist(p, l['ship']) < 120 or min(dist(p, x['p']) for x in l['planets']) < 110: no('bu1'); continue
        tu = dict(kind='shell', p=rd(p), aim=round(math.degrees(math.atan2(cc[1] - p[1], cc[0] - p[0])), 2), reach=round(float(np.hypot(*(cc - p))), 1), period=240, phase=0.0, strong=True)
        h = hit_h(tu['reach'])
        if 240 < h + M.BURST_F: no('bu2'); continue
        tu['phase'] = round(((h - (L + tb)) % 240)/60, 4); l2 = copy.deepcopy(l); l2['turret'].append(tu)
        q2 = go(l2, S1(c))
        if q2['seal_n'][0] or not alive(q2, b1 + 100): no('bu3'); continue
        E = [S[0], max(0, S[1] - 12), S[2] + 8, S[3] + 4, S[4]]  # 더 일찍·길게
        if not go(l2, [[x] for x in E])['seal_n'][0]: no('bu4'); continue
        if os.environ.get('BU5', '1') == '1' and go(orig(l2, ('turret', len(l2['turret']) - 1)), [[x] for x in E])['seal_n'][0]: no('bu5'); continue  # 원본 탄(직접 맞을 때만)은 E를 안 잠가야
        c['l'] = l2; c['tb'] = tb; c['bc'] = cc; return c
    return None
def st_tk(r, c):  # 급유선: 밀기 1 끝 뒤 길을 가로지르는 캡슐
    U = r.uniform; l, S = c['l'], c['S']; b1 = S[1] + S[2]; q, T = xy(l, S); ks = [k for k in range(b1 + 10, min(len(T) - 2, b1 + 120)) if inb(T[k], 70)]
    if not ks: return no('tk0')
    rr = np.random.default_rng(int(r.integers(1 << 30))); m = 600; t = tk(l)
    Xc = [rr.integers(0, PER, m), np.clip(S[1] + rr.integers(-25, 26, m), 0, None), np.clip(S[2] + rr.integers(-8, 9, m), 1, t), np.full(m, 600), np.zeros(m, int)]; best = None
    for _ in range(25):
        k = int(r.choice(ks)); a = hd(T, k) + r.choice([-1, 1])*U(55, 125); D = U(130, 330); p = T[k, :2] - u(a)*D; reach = round(D + U(40, 220))
        if not inb(p, 30) or not inb(p + u(a)*reach, 10) or min(dist(p, x['p']) for x in l['planets'] + l['turret']) < 100 or dist(p, l['ship']) < 100: no('tk1'); continue
        ph = round(float((30 + (D - 18)/3 - S[0] - k) % 300)/60, 3); l2 = copy.deepcopy(l); l2['turret'].insert(0, dict(p=rd(p), kind='tanker', aim=round(a % 360, 1), reach=reach, period=300, phase=ph))
        q2, T2 = xy(l2, S)
        if q2['cap_n'][0] < 1: no('tk2'); continue
        v = float((go(l2, Xc, maxf=k + 80)['cap_n'] > 0).mean())
        if best is None or v > best[0]: best = (v, l2, k)
    if best is None or best[0] < .05: return no('tk3')
    c['l'] = best[1]; c['kt'] = best[2]; return c
def st_m(r, c):  # 행성 M + 역중력건: 뒤집힌 M이 캡슐 뒤 길을 바깥으로 밀어 냄(원본 중력건 = 끌어당김 → 길이 달라짐)
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); ks = [k for k in range(c['kt'] + 10, min(len(T) - 2, c['kt'] + 140)) if inb(T[k], 90)]
    if not ks: return no('m0')
    for _ in range(25):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(85, 150))
        if not (inb(p, 60) and min(dist(p, x['p']) for x in l['planets']) >= 200 and min(dist(p, x['p']) for x in l['turret']) >= 100): no('m1'); continue
        for _ in range(20):
            d = U(150, 240); gp = V_(p) + d*u(U(0, 360))
            if inb(gp, 30) and np.hypot(*(T[:k + 40, :2] - gp).T).min() > 90 and min(dist(gp, t['p']) for t in l['turret']) > 80 and min(dist(gp, x['p']) for x in l['planets']) > 110: break
        else: no('gun0'); continue
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rd(p), cls=1))
        gn = dict(kind='gun', p=rd(gp), aim=round(math.degrees(math.atan2(p[1] - gp[1], p[0] - gp[0])), 2), reach=round(d - 66, 1), period=240, phase=0.0, target=PM, up=False, strong=True)
        l2['turret'].append(gn); live = np.array([alive(go(l2, S1(c)), k + 100) for gn['phase'] in [round(4*i/60, 4) for i in range(60)]])
        if not .15 <= live.mean() <= .85: no('gun1'); continue
        cc, n = runs(live)
        if n < 5: no('gun2'); continue
        gn['phase'] = round(4*cc/60, 4); q2 = go(l2, S1(c))
        if not alive(q2, k + 100): no('gun3'); continue
        if not moved(l2, orig(l2, ('turret', GN)), S, k + 90, 30): no('gun4'); continue  # 원본 중력건(× 0.5)이면 길이 30px 넘게 달라져야
        c['l'] = l2; c['km'] = k; return c
    return None
def st_p2(r, c):  # 밀기 2: M 뒤(남은 탱크 + 캡슐 25%)
    U = r.uniform; l, S = c['l'], c['S']; t = tk(l); rest = min(t, t - S[2] + int(round(.25*t)))
    if rest < 6: return no('p20')
    q, T = xy(l, S[:4] + [0]); ks = [k for k in range(c['km'] - 10, min(len(T) - 2, c['km'] + 90)) if k > S[1] + S[2] + 10 and inb(T[k], 130)]
    if not ks: return no('p21')
    a2 = int(r.choice(ks)); S[3] = a2 - S[1] - S[2]; S[4] = rest - int(math.ceil(float(os.environ.get('FUL', .1))*1.25*t)) - int(r.integers(0, 3))  # 기본 해법 연료 ≤ 90%
    if S[4] <= t - S[2]: return no('p2f')
    q, T = xy(l, S)
    if not alive(q, a2 + S[4] + 80): return no('p22')
    T0 = xy(l, S[:4] + [0])[1]; k = min(len(T), len(T0), a2 + S[4] + 120) - 1
    if np.hypot(*(T[k, :2] - T0[k, :2])) < 40: return no('p23')
    c['a2'] = a2; return c
def st_tg(r, c):  # 강화 TGF: 밀기 2 시작 132~160f 전에 섬광(우주선은 영역 = 몸체 + 135 안) → 잠김 120f가 밀기 2 직전에 끝남, 더 일찍 밀면 잠김
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); a2 = c['a2']; ks = [k for k in range(max(S[1] + S[2] + 2, a2 - 160), a2 - 131) if 0 < k < len(T) - 2 and inb(T[k], 60)]
    if not ks: return no('tg0')
    for _ in range(40):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(80, 140))
        if not inb(p, 55) or min(dist(p, x['p']) for x in l['planets']) < 180 or min(dist(p, x['p']) for x in l['turret']) < 90: no('tg1'); continue
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rd(p), cls=0, ab='tgf', strong=True, phase=round(((-(k + S[0])) % 240)/60, 4)))
        if not alive(go(l2, S1(c)), a2 + S[4] + 60): no('tg2'); continue
        E = [S[0], S[1], S[2], S[3] - 25, S[4]]
        if alive(go(l2, [[x] for x in E]), a2 + S[4] + 60) and alive(go(g.off(l2, ('planets', TG)), [[x] for x in E]), a2 + S[4] + 60) and \
           float(np.hypot(*(xy(l2, E)[1][a2 + S[4] + 40, :2] - xy(g.off(l2, ('planets', TG)), E)[1][a2 + S[4] + 40, :2]))) < 10: no('tg3'); continue
        c['l'] = l2; return c
    return None
def cross(T, p, f0=0):  # 원반 반경 180을 넘는 프레임들
    d = np.hypot(*(T[:, :2] - p).T) - M.DISK_RADIUS; return [k for k in range(max(1, f0), len(T)) if d[k - 1]*d[k] <= 0]
def gap_ok(T, p, ks, L, ph, m=8):  # 넘는 프레임마다 틈 안(틈 반각 30°, 여유 m°)
    for k in ks:
        a = math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])); x = (a - ph - 360*(L + k)/M.DISK_PERIOD) % 180
        if not (x < 30 - m or x > 150 + m): return False
    return True
def st_sm(r, c):  # 초대질량 블랙홀: 밀기 2 뒤 길이 강착원반(180)을 가로지름 — 원반 위상을 틈에 맞춤(넘는 때가 둘이면 둘 다)
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); a2 = c['a2']; ks = [k for k in range(a2 + 5, min(len(T) - 2, a2 + S[4] + 70)) if inb(T[k], 100)]
    if not ks: return no('sm0')
    for _ in range(20):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(float(os.environ.get('SMA', 200)), float(os.environ.get('SMB', 330))))
        if not inb(p, 70) or min(dist(p, x['p']) for x in l['planets']) < 260 or min(dist(p, x['p']) for x in l['turret']) < 200 or dist(p, l['ship']) < 400: no('sm1'); continue
        l2 = copy.deepcopy(l); l2['smbh'] = [dict(p=rd(p), phase=0.0)]; q2, T2 = xy(l2, S); e = len(T2) if q2['res'][0] == 0 else int(q2['fr'][0])
        xs = cross(T2[:e + 1], V_(p), k - 60)
        if not xs: no('sm2'); continue
        a0 = math.degrees(math.atan2(T2[xs[0], 1] - p[1], T2[xs[0], 0] - p[0])); ph0 = (a0 - 360*(S[0] + xs[0])/M.DISK_PERIOD) % 360
        for dph in (0, -10, 10, -18, 18):
            l2['smbh'][0]['phase'] = round((ph0 + dph) % 360, 1); q3, T3 = xy(l2, S); e3 = len(T3) if q3['res'][0] == 0 else int(q3['fr'][0])
            if q3['res'][0] == 14: continue
            xs3 = cross(T3[:e3 + 1], V_(p), k - 60)
            if xs3 and gap_ok(T3, V_(p), xs3, S[0], l2['smbh'][0]['phase'], 4) and alive(q3, xs3[-1] + 60): break
        else: no('sm3'); continue
        if not moved(l2, g.off(l2, ('smbh', 0)), S, xs3[-1] + 30, 30): no('sm4'); continue
        c['l'] = l2; c['ks'] = xs3[-1]; return c
    return None
def nowm(l): l = copy.deepcopy(l); l['worm'] = []; return l
def st_w(r, c):  # 불안정 웜홀: 원반 뒤 길 위 입구 · 출구 A(이어지는 길 → Goal) · B(다른 곳)
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); P = [x['p'] for x in l['planets']] + [l['smbh'][0]['p']]
    ks = [k for k in range(c['ks'] + 5, min(len(T) - 2, c['ks'] + 110)) if inb(T[k], 90) and min(dist(T[k], z) for z in P) > 110 and min(dist(T[k], t['p']) for t in l['turret']) > 70]
    if not ks: return no('w0')
    k = int(r.choice(ks)); e = T[k, :2]; h = hd(T, k)
    WAD = float(os.environ.get('WAD', 250))  # 셋째 바퀴 ①: 출구 A 뒤 길을 웜홀 없는 길 다발(기본 + 이웃 조작)에서 WAD px 넘게
    if WAD > 0:
        NB = []
        for d in [(0, 0, 0, 0, 0), (12, 0, 0, 0, 0), (-12, 0, 0, 0, 0), (0, 5, 0, 0, 0), (0, -5, 0, 0, 0), (0, 0, 5, 0, 0), (0, 0, -5, 0, 0), (0, 0, 0, 8, 0), (0, 0, 0, -8, 0), (0, 0, 0, 0, 5), (0, 0, 0, 0, -5)]:
            S_ = [max(1 if i in (2, 4) else 0, S[i] + d[i]) for i in range(5)]; S_[0] %= PER; Tn = xy(nowm(l), S_)[1]
            if len(Tn) > k: NB.append(Tn[k:, :2])
        NB = np.concatenate(NB) if NB else np.zeros((0, 2))
    for _ in range(25):
        A = V_((U(150, W - 150), U(110, H - 110))); B = V_((U(150, W - 150), U(110, H - 110)))
        if not all(inb(A + u(h)*d_, 70) for d_ in (150, 300, 420)): no('w1a'); continue
        if min(dist(A, z) for z in P + [e]) < 170 or min(dist(B, z) for z in P + [e]) < 170 or dist(A, B) < 260 or dist(A, P[-1]) < 300: no('w1'); continue
        a_ = rd(44*u(h)); g0 = (S[0] + k) % 240; ph = int((r.integers(25, 95) - g0) % 240)
        l2 = copy.deepcopy(l); l2['worm'] = [dict(p=rd(e), partner=1, alt=2, ph=ph, off=a_, off_b=a_), dict(p=rd(A), partner=-1, exit=True), dict(p=rd(B), partner=-1, exit=True)]
        q2, T2 = xy(l2, S)
        if q2['warped'][0] != 1 or not alive(q2, k + 100): no('w2'); continue
        if WAD > 0 and len(NB):
            j = next((j for j in range(max(1, k - 5), len(T2)) if dist(T2[j, :2], T2[j - 1, :2]) > 60), None)
            if j is None: no('w3'); continue
            dd = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(T2[j:, :2], axis=0).T))]); EX = T2[j:, :2][dd <= 300]
            if np.sqrt(((EX[:, None, :] - NB[None]) ** 2).sum(-1)).min() < WAD: no('wad'); continue
        if os.environ.get('WNP', '1') == '1':  # 셋째 바퀴: 밀기 1 없는·밀기 2 없는(또는 1/3) 길은 웜홀에 안 들어가야
            V = [S[:2] + [0] + S[3:], S[:4] + [0], S[:4] + [max(1, S[4]//3)]]
            if any(go(l2, [[x] for x in v])['warped'][0] == 1 for v in V): no('wnp'); continue
        c['l'] = l2; c['kw'] = k; return c
    return None
CS = 20; NX, NY = W//CS, H//CS
def pmap(l_, P_, f0=0):  # 경로마다 한 번: 지나간 20px 칸(+이웃 1칸) 비율, frame f0 뒤만 (t152h_g 그대로)
    P_ = [np.asarray(x) for x in P_]; qq = go(l_, P_, trace=True); x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); n = x.shape[1]
    end = np.where(qq['res'] > 0, qq['fr'], 10**6); fr = np.arange(len(x))[:, None]; ok_ = (fr >= f0) & (fr < end[None]) & (x > 0) & (x < W) & (y > 0) & (y < H)
    cx = (x[ok_]//CS).astype(int); cy = (y[ok_]//CS).astype(int); pid = np.broadcast_to(np.arange(n)[None], x.shape)[ok_]; Mx = np.zeros((NX + 2, NY + 2))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            k_ = np.unique(pid*1000000 + np.clip(cx + dx, 0, NX - 1)*1000 + np.clip(cy + dy, 0, NY - 1)); np.add.at(Mx, ((k_ % 1000000)//1000, k_ % 1000), 1)
    return np.minimum(Mx[:NX, :NY]/n, 1)
def st_G(r, c):  # Goal = 통과 지도 칸: 이웃 조작은 오고 밀기 하나 뺀·캡슐 없는·웜홀 없는·방치 길은 안 오는 칸
    l, S = c['l'], c['S']; kf = c['kw']; t = tk(l)
    d_ = np.arange(-9, 10, 3); Pm = V_([(S[0] + a, S[1] + b, S[2], S[3] - b + gg, S[4]) for a in d_ for b in d_ for gg in np.arange(-12, 13, 4)]).T
    P0 = Pm.copy(); P0[4] = 0; P1 = Pm.copy(); P1[2] = 0; Pi = Pm.copy(); Pi[2] = 0; Pi[4] = 0; Pi[0] = (np.arange(Pi.shape[1])*37) % PER
    rr = np.random.default_rng(int(r.integers(1 << 30))); m = 1500; Xr = V_([rr.integers(0, PER, m), rr.integers(0, 150, m), rr.integers(1, t + 1, m), rr.integers(0, 300, m), rr.integers(1, t + 1, m)])
    X0 = Xr.copy(); X0[4] = 0; X0 = X0[:, X0[2] <= t - 4]; lt = g.rm(l, ('turret', TK)); lw = nowm(l)
    g0 = pmap(l, Pm, kf); BV = V_([pmap(l, P0), pmap(l, P1), pmap(l, Pi), pmap(lt, Pm), pmap(lw, Pm)]); bad = BV.max(0)
    pf = pmap(l, Xr); pn = np.max([pmap(l, X0), pmap(lw, Xr)], 0)
    C = np.array([((i_ + .5)*CS, (j_ + .5)*CS) for i_ in range(NX) for j_ in range(NY)]).reshape(NX, NY, 2)
    P = [x['p'] for x in l['planets']]; far = np.ones((NX, NY), bool)
    for z in P: far &= np.hypot(C[..., 0] - z[0], C[..., 1] - z[1]) > 100
    z = l['smbh'][0]['p']; far &= np.hypot(C[..., 0] - z[0], C[..., 1] - z[1]) > 200
    for w_ in l['worm']: far &= np.hypot(C[..., 0] - w_['p'][0], C[..., 1] - w_['p'][1]) > 150
    far &= (C[..., 0] > 60) & (C[..., 0] < W - 60) & (C[..., 1] > 60) & (C[..., 1] < H - 60)
    GPN = float(os.environ.get('GPN', .3)); okc = far & (bad <= .03) & (pn <= GPN*np.maximum(pf, .003)); v = np.where(okc, g0, -9); i_, j_ = np.unravel_index(int(np.argmax(v)), v.shape)
    if os.environ.get('GTOP'):  # 위 칸 GTOP개를 실제로 잼: 웜홀 없이·밀기 2 없이 이기는 비율이 가장 낮은 칸(작은 표본)
        Xs = X_(l, m=int(os.environ.get('GTM', 500)), step=24); kk = Xs[2] <= t - 4; best = None
        for f_ in np.argsort(-v.ravel())[:int(os.environ['GTOP'])]:
            a_, b_ = np.unravel_index(int(f_), v.shape)
            if v[a_, b_] < .05: break
            l['G'] = rd(C[a_, b_]); q = go(l, S1(c)); Sg = list(c['S'])
            if not (q['res'][0] == 1 and q['warped'][0] == 1):
                qq = go(l, list(Pm)); wi = np.where((qq['res'] == 1) & (qq['warped'] == 1))[0]
                if not len(wi): continue
                Sg = [int(x) for x in Pm[:, wi[len(wi)//2]]]
            w_ = Wn(l, Xs)[0]; n_ = int(w_.sum())
            if n_ < 8: continue
            nw_ = Wn(nowm(l), Xs)[0].sum()/n_; np2_ = (Wn(l, g.z(Xs, 4))[0] & kk[None]).sum()/max(1, (w_ & kk[None]).sum()); sc_ = nw_ + np2_
            if best is None or sc_ < best[0]: best = (sc_, a_, b_, round(float(nw_), 3), round(float(np2_), 3), Sg)
        if best is None: return no('Gtop')
        i_, j_ = best[1], best[2]; c['gt'] = best[3:5]; c['S'] = best[5]
    if g0[i_, j_] < .05: return no('Gw_g0')
    if not okc[i_, j_]: return no('Gw_bad')
    l['G'] = rd(C[i_, j_]); q = go(l, S1(c))
    if not (q['res'][0] == 1 and q['warped'][0] == 1):
        qq = go(l, list(Pm)); wi = np.where((qq['res'] == 1) & (qq['warped'] == 1))[0]
        if not len(wi): return no('G1')
        c['S'] = [int(x) for x in Pm[:, wi[len(wi)//2]]]
    c['gs'] = (round(float(g0[i_, j_]), 3), round(float(bad[i_, j_]), 3), round(float(pn[i_, j_]), 4), round(float(pf[i_, j_]), 4)); return c
def wband(l, S, kw):  # 웜홀 출구 A로 들어가 kw + 60까지 사는 a1·N1 띠(뒤 조작 절대 frame 고정)
    out = []
    for ax in (1, 2):
        P = np.tile(V_(S, int), (19, 1)); d = np.arange(-9, 10); P[:, ax] += d; P[:, 3] -= d; P[:, 1:] = np.maximum(P[:, 1:], 0)
        q = go(l, P.T, maxf=kw + 80); h = (q['warped'] == 1) & ((q['res'] == 0) | (q['fr'] > kw + 60)); a = b = 9
        if not h[9]: out.append(0); continue
        while a > 0 and h[a-1]: a -= 1
        while b < 18 and h[b+1]: b += 1
        out.append(b - a + 1)
    return out
def st_bd(r, c):
    b = wband(c['l'], c['S'], c['kw']); no('bd%d' % min(b))
    return c if min(b) >= int(os.environ.get('BDMIN', 5)) else None
def st_nd(r, c):  # 기본 해법은 캡슐 없이 짐(nd2, 138 INBOX (A))
    l, S = c['l'], c['S']
    if go(g.rm(l, ('turret', TK)), S1(c))['res'][0] == 1: return no('nd2')
    return c
def st_fm0(r, c):  # FMLATE: 거대 플레어 자리 잡이(맵 밖, 영향 없음) — 맨 끝 st_fl이 옮김
    c['l']['planets'].append(dict(p=(-5000.0, -5000.0), cls=0, ab='magnetar', strong=True, spin=int(r.choice([-1, 1])), phase=0.0)); return c
def fl_hits(x, y, end, Ls, p, phis):  # 거대 링 해석 판정(sim42 T145b 식): 셀마다 phis 각각에 맞는지 (len(phis), n) — 길은 영향권 밖이라 플레어가 길을 안 바꿈
    D = np.hypot(x - p[0], y - p[1]); Dp = np.vstack([D[:1], D[:-1]]); fr = np.arange(len(D))[:, None]
    zf, zc = np.where((D < M.PLANET[0][1]*M.FLARE_REACH + 30) & (fr < end[None]) & (fr >= 1)); out = np.zeros((len(phis), D.shape[1]), bool)
    if not len(zf): return out
    d, dp = D[zf, zc], Dp[zf, zc]
    for i, ph in enumerate(phis):
        n_ = zf + ph + Ls[zc]; k = n_ % M.SGR_PERIOD; fl = (n_ // M.SGR_PERIOD) % M.FLARE_EVERY == M.FLARE_EVERY - 1; R2 = M.PLANET[0][0] + k*M.FLARE_STEP; s2 = d - R2
        h = fl & (R2 < M.PLANET[0][1]*M.FLARE_REACH) & ((np.abs(s2) <= M.FLARE_HALF_W) | ((k >= 1) & ((dp - (R2 - M.FLARE_STEP))*s2 < 0)))
        np.logical_or.at(out[i], zc[h], True)
    return out
def st_fl(r, c):  # 거대 플레어를 맨 끝에: 기본 길에서 215px 넘게(작은 링·중력·꺾임 안 닿음) — 거대 링만 L 박자로 이긴 칸을 끊음
    U = r.uniform; l, S = c['l'], c['S']; q, T = xy(l, S); X = X_(l); w, _ = Wn(l, X); V = g.wins(X, w); n0 = len(V)
    if os.environ.get('FLDUMP'): json.dump(json.load(open('_t156c_fl.json')) + [[l, S]] if os.path.exists('_t156c_fl.json') else [[l, S]], open('_t156c_fl.json', 'w'))
    if n0 < 12: return no('fl0')
    qq = go(l, list(V.T), trace=True); x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); end = np.where(qq['res'] > 0, qq['fr'], 10**6); Ls = V[:, 0] % PER
    Lu = np.unique(Ls); phis = np.arange(0, 900, 3); dB = np.arange(-9, 10); best = None
    P = [z['p'] for z in l['planets'][1:]]; Z = l['smbh'][0]['p']; e = len(T) if q['res'][0] == 0 else int(q['fr'][0]) + 1
    ks = [k for k in range(5, min(e - 2, S[1] + S[2] + 90)) if inb(T[k], 40)]
    for _ in range(int(os.environ.get('FLN', 40))):
        k = int(r.choice(ks)); p, _ = side(T, k, r.choice([-1, 1])*U(float(os.environ.get('FLA', 220)), float(os.environ.get('FLB', 300))))
        if not inb(p, 55) or np.hypot(*(T[:e, :2] - p).T).min() < 215 or dist(p, l['ship']) < 140 or min(dist(p, z) for z in P) < 200 or dist(p, Z) < 260 \
           or min(dist(p, t['p']) for t in l['turret']) < 90 or min(dist(p, w_['p']) for w_ in l['worm']) < 100 or dist(p, l['G']) < 100: no('fl1'); continue
        H = fl_hits(x, y, end, Ls, p, phis); Hb = fl_hits(T[:e, :1], T[:e, 1:2], np.array([e]), np.array([S[0] % PER]), p, np.arange(0, 900))[:, 0]
        for i, ph in enumerate(phis):
            if Hb[(ph + dB) % 900].any(): continue
            kf = H[i].mean(); og = kf/max(1e-9, 1 - kf); Lw = len(np.unique(Ls[~H[i]]))/len(np.arange(0, PER, 12))
            if not (.3 <= og <= float(os.environ.get('FLOG', 1.2)) and Lw >= .15 and Lw <= float(os.environ.get('FLLW', 1))): continue  # FLLW: 마감 바퀴 창 상한(.22)
            near = Hb[(ph + np.r_[-60:-10, 11:61]) % 900].mean()  # 기본 L 곁이 끊기면 더 좋음
            sc = -abs(og - .45) + .5*near
            if best is None or sc > best[0]: best = (sc, p, ph, og, Lw, near)
    if best is None: return no('fl2')
    l2 = copy.deepcopy(l); l2['planets'][FM]['p'] = rd(best[1]); l2['planets'][FM]['phase'] = round(best[2]/60, 4)
    if go(l2, S1(c))['res'][0] != 1: return no('fl3')
    c['l'] = l2; c['fl'] = tuple(round(float(v), 3) for v in best[2:]); return c
FMLATE = os.environ.get('FMLATE', '1') == '1'
STG = [(st_fm0 if FMLATE else st_fm, 1 if FMLATE else 6), (st_bu, 3), (st_tk, 4), (st_m, 5), (st_p2, 5), (st_tg, 2), (st_sm, 6), (st_w, 4), (st_bd, 1), (st_G, 2), (st_nd, 1)] + ([(st_fl, 1)] if FMLATE else [])
DL = TDL = 1e18; TM = {}
def gen(r, c=None, i=0):
    global TDL
    if c is None: c = st0(r, None); TDL = time.time() + 40
    if i == len(STG): return c['l'], c['S']
    f, n = STG[i]
    for _ in range(n):
        if time.time() > min(DL, TDL): return None
        t_ = time.time(); x = f(r, copy.deepcopy(c)); TM[f.__name__] = TM.get(f.__name__, 0) + time.time() - t_
        if x:
            y = gen(r, x, i + 1)
            if y: return y
def X_(l, m=500, seed=11, step=12):
    rr = np.random.default_rng(seed); T = tk(l); I = lambda a, b: rr.integers(a, b, m); return [np.arange(0, PER, step), I(0, 150), I(1, T + 1), I(0, 300), I(1, T + 1)]
def Wn(l, X): q = go(l, g.fl_(X)); return (q['res'] == 1).reshape(len(X[0]), -1), q
def orig(l, k): l = copy.deepcopy(l); l[k[0]][k[1]].pop('strong', None); return l
def smo(l): return g.off(l, ('smbh', 0))  # 무효 = 블랙홀 수치·고리 없음
def wfix(l): l = copy.deepcopy(l); l['worm'][0]['item'] = 'ability_off'; return l
def ch(l2, X, w, n): v = Wn(l2, X)[0]; return float(((w & ~v).sum() + (v & ~w).sum())/n), float(v.any(1).mean())
def fuel_use(l, S): t = tk(l); return (S[2] + S[4])/(t + .25*t)
def ev(l, full_=False):
    X = X_(l, m=int(os.environ.get('EVM', 500))); w, q = Wn(l, X); n = int(w.sum())
    if n < 10: return -1, dict(n=n)
    Lw = float(w.any(1).mean())
    np1 = float(Wn(l, g.z(X, 2))[0].sum()/n); kk = X[2] <= tk(l) - 4; np2 = float((Wn(l, g.z(X, 4))[0] & kk[None]).sum()/max(1, (w & kk[None]).sum()))
    nw = float(Wn(nowm(l), X)[0].sum()/n)
    og, _ = ch(orig(l, ('planets', FM)), X, w, n); fo, foL = ch(g.off(l, ('planets', FM)), X, w, n)
    bu, buL = ch(orig(l, ('turret', BU)), X, w, n); gu, _ = ch(orig(l, ('turret', GN)), X, w, n); tg, _ = ch(orig(l, ('planets', TG)), X, w, n)
    sm, _ = ch(smo(l), X, w, n); wf, _ = ch(wfix(l), X, w, n); bo, boL = ch(g.off(l, ('turret', BU)), X, w, n)
    E = math.exp; s = E(-8*max(0, .15 - Lw)/.15)*E(-12*max(0, Lw - .22))*E(-6*max(0, np1 - .02))*E(-6*max(0, np2 - .02))*E(-6*max(0, nw - .02)) \
        *E(-3*max(0, .3 - og))*E(-3*max(0, .3 - bu))*E(-3*max(0, .3 - gu))*E(-3*max(0, .3 - tg))*E(-3*max(0, .3 - sm))*E(-3*max(0, .3 - wf)) \
        *E(-2*max(0, 1.25 - max(foL, boL)/Lw))*min(1, n/150)**.3
    idl = g.idle(l, 6); s *= E(-.5*idl)
    V = g.wins(X, w); V = V[np.random.default_rng(5).permutation(len(V))[:30]]; B = [g.bands(l, v.tolist()) for v in V]; bb = max((min(b[:4] + [b[4] + 4]), b) for b in B)
    s *= .1 + .9*min(1, max(0, (bb[0] - 2)/6))**1.5
    sv = V[B.index(bb[1])].tolist(); nd2 = int(go(g.rm(l, ('turret', TK)), [[x_] for x_ in sv])['res'][0] == 1); s *= .05 if nd2 else 1
    fu = fuel_use(l, sv); s *= E(-6*max(0, fu - .9))
    return s, dict(bd=bb[1], nd2=nd2, fu=round(fu, 2), sol=sv if full_ else None, idl=idl, n=n, Lw=round(Lw, 3), np1=round(np1, 2), np2=round(np2, 2), nw=round(nw, 2),
                   og=round(og, 2), foL=round(foL/Lw, 2), bu=round(bu, 2), boL=round(boL/Lw, 2), gu=round(gu, 2), tg=round(tg, 2), sm=round(sm, 2), wf=round(wf, 2))
def ok(l):
    P = [q['p'] for q in l['planets']]; T = [t['p'] for t in l['turret']]; Wp = [w['p'] for w in l['worm']]; G = l.get('G'); Z = l['smbh'][0]['p']
    return all(inb(p, 55) for p in P) and all(inb(t, 25) for t in T) and all(inb(w, 60) for w in Wp) and inb(Z, 70) and all(dist(P[i], P[j]) > 200 for i in range(len(P)) for j in range(i)) \
        and all(dist(t, p) > 90 for t in T for p in P + [l['ship']]) and all(dist(T[i], T[j]) > 80 for i in range(len(T)) for j in range(i)) and all(dist(w, p) > 100 for w in Wp for p in P) \
        and all(dist(Wp[i], Wp[j]) > 150 for i in range(3) for j in range(i)) and all(dist(Z, p) > 260 for p in P) and all(dist(Z, t) > 200 for t in T) and all(dist(Z, w) > 200 for w in Wp[1:]) and dist(Z, Wp[0]) > 120 \
        and .3 <= l['fuel'] <= .7 and 320 <= l['vmax'] <= 480 and (G is None or (inb(G, 55) and all(dist(G, p) > 100 for p in P) and all(dist(G, w) > 60 for w in Wp) and dist(G, Z) > 200))
def mut(l, r, sc, S=None):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 15))
        if k < 3: q = l['planets'][k]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
        elif k == 3: q = l['planets'][FM]; q['phase'] = round((q['phase'] + N(0, .2*sc)) % 15, 3)
        elif k == 4: q = l['turret'][int(r.integers(3))]; q['phase'] = round((q['phase'] + N(0, .1*sc)) % (q['period']/60), 4)
        elif k == 5: q = l['turret'][int(r.integers(3))]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2)); q['aim'] = round(q['aim'] + N(0, 3*sc), 1)
        elif k == 6: q = l['worm'][int(r.integers(3))]; q['p'] = rd(V_(q['p']) + N(0, 10*sc, 2))
        elif k == 7: q = l['worm'][0]; q['ph'] = int((q['ph'] + N(0, 12*sc)) % 240)
        elif k == 8: l['vmax'] = float(round(l['vmax'] + N(0, 12*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2)
        elif k == 9: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        elif k == 10: l['G'] = rd(V_(l['G']) + N(0, 14*sc, 2))
        elif k == 11: q = l['smbh'][0]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
        elif k == 12: q = l['smbh'][0]; q['phase'] = round((q['phase'] + N(0, 6*sc)) % 360, 1)
        elif k == 13: q = l['planets'][TG]; q['phase'] = round((q['phase'] + N(0, .1*sc)) % 4, 4)
        else: q = l['worm'][0]; o = V_(q['off']) + N(0, 4*sc, 2); q['off'] = rd(o); q['off_b'] = rd(o)
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); DL = t0 + secs; C = []; ng = 0
    if md == 'gen':
        while time.time() < DL:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; s, m = ev(l); C.append((dict(m, s=s), l, S)); print(len(C), round(s, 4), m, S, round(time.time() - t0), flush=True)
        C.sort(key=lambda o: -o[0]['s']); json.dump(C[:8], open(f't156c_p_{seed}.json', 'w')); print('gen', ng, 'built', len(C), dict(FAIL), {k: round(v) for k, v in TM.items()}, round(time.time() - t0))
    else:
        pool = [(o, l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))][:int(os.environ.get('TOPK', 6))]; pool = [(ev(l)[0], l, S) for o, l, S in pool]; it = 0
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); s, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2]), S); it += 1
            if not ok(l2): continue
            s2, m = ev(l2)
            if s2 > s: pool[i] = (s2, l2, S); print(round(time.time() - t0), i, round(s2, 4), m, flush=True)
        pool.sort(key=lambda x: -x[0]); json.dump([(dict(s=s), l, S) for s, l, S in pool], open(f't156c_o{seed}.json', 'w')); print('it', it, [round(p[0], 4) for p in pool])
