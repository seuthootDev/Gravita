# T152i Stage 139 본 맵 생성기(강화 테서랙트): 연사 포대 줄 → 밀기 1 → 확산 봉인탄 폭발 원(터질 때 안이면 90f 잠김) →
#  [본 맵 1] 붉은 주황 블랙홀(연료 tf) / [본 맵 2] ● 허리케인(답, 강화 storm) 고리가 감아 → 강화 설치탄의 자기꼬리 영역(480f 중 240f) → Goal.
# planets = [자기꼬리 행성(강화 mag, 모든 모드)]. turret = [연사(strong laser 240), 확산 봉인탄(strong shell 240), 강화 설치탄(deploy mag 480)]. storm = [허리케인(본 맵 2만)].
# mode 0 = 답 없음, 1 = 본 맵 1(블랙홀, 연료 tf), 2 = 답. S = [L, a1, N1, g, N2] (본 맵 2, 밀기 하나면 g = N2 = 0).
# python t152i_g.py gen|opt <seed> <secs> [in.json ...] → t152i_p_<seed>.json
import sys, json, time, math, copy, os, numpy as np, t152i_fast as F
W, H = 1600, 756; MF = 900; FAIL = {}; PER = F.PER; V_ = np.array; M = F.M; LA, SE, DP = 0, 1, 2
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return np.array([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def tk(l, mode=2): return int(round((l['tf'] if mode == 1 else l['fuel'])*60))
def full(l, mode=2):
    l = dict(l); O = l.pop('O_', None); l.pop('S1', None); tf = l.pop('tf', None)
    if mode != 2: l['storm'] = []
    if mode == 1 and O is not None: l['tess'] = dict(hole=[tuple(O)], room=None, points=[]); l['fuel'] = tf
    return l
def go(l, X, mode=2, maxf=MF, **kw): return F.run(full(l, mode), *X, maxf=maxf, **kw)
def xy(l, S, mode=2, maxf=MF): q = go(l, [[s] for s in S], mode, maxf, trace=True); return q, V_([(a[0][0], a[1][0], a[2][0], a[3][0]) for a in q['tr']])
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def alive(q, upto=None): return q['res'][0] in (0, 1, 17) or (upto is not None and q['fr'][0] > upto)
def near(T, c): return int(np.argmin(np.hypot(*(T[:, :2] - V_(c)).T)))
def hit_h(reach):
    a = 0
    while M.TU_BODY + M.SHELL_SPEED*a/60 <= reach: a += 1
    return M.SHELL_WARN + a
def dep_c(t): return V_(t['p']) + t['reach']*u(t['aim'])
def sweepL(l, S, mode=2, step=4, maxf=MF):  # 기본 입력의 출발 L만 훑기
    Ls = np.arange(0, PER, step); return go(l, [Ls] + [np.full(len(Ls), s) for s in S[1:]], mode, maxf)
def st0(r):
    U = r.uniform
    l = dict(ship=rd((U(80, 130), U(180, 580))), v0=rd(U(160, 240)*u(U(-20, 20))), wb=(0, 0, W, H), fuel=round(U(.5, .85), 2), margin=160., vmax=float(round(U(380, 560))),
             planets=[], turret=[], storm=[], refl=[]); l['tf'] = round(min(1.3, l['fuel'] + U(.15, .4)), 2)
    return l, [0, int(U(0, 30)), int(U(.5, 1)*tk(l)), 0, 0]
def st_la(r, l, S):  # 연사 포대: 출발 직선을 가로지름(출발 박자 문)
    q, T = xy(l, S, 0); ks = [k for k in range(20, min(len(T) - 2, 80)) if inb(T[k], 110)]
    if not ks: return no('la0')
    k = int(r.choice(ks)); h = math.degrees(math.atan2(T[k, 3], T[k, 2])); LAA = [float(x) for x in os.environ.get('LAA', '60,120').split(',')]; a_ = h + r.choice([-1, 1])*r.uniform(*LAA); d = r.uniform(150, 260); p = T[k, :2] + d*u(a_)
    if not inb(p, 30) or dist(p, l['ship']) < 100: return no('la1')
    la = dict(kind='laser', p=rd(p), aim=round(math.degrees(math.atan2(T[k, 1] - p[1], T[k, 0] - p[0])), 2), reach=round(d + r.uniform(50, 140), 1), period=240, phase=0.0, strong=True)
    l['turret'].append(la)
    for ph in r.permutation(np.arange(0, 240, 6)):
        la['phase'] = round(ph/60, 4); q = sweepL(l, S, 0, 4, 200); hit = (q['res'] == 15).mean()
        if float(os.environ.get('LAH', .2)) <= hit <= .55 and q['res'][0] != 15: return True
    l['turret'].pop(); return no('la2')
def st_se(r, l, S):  # 확산 봉인탄: 밀기 1 끝 곁에서 터짐 → 터질 때 원 안이면 잠김 → 밀기가 잘림
    q, T = xy(l, S, 0); e = S[1] + S[2]; ks = [k for k in (range(max(10, S[1] - 5), min(len(T) - 2, S[1] + 25)) if os.environ.get('SE0') else range(max(10, e - 25), min(len(T) - 2, e + 10))) if inb(T[k], 100)]
    if not ks: return no('se0')
    k = int(r.choice(ks)); c = T[k, :2] + r.uniform(-40, 40)*u(r.uniform(0, 360)); d = r.uniform(150, 280); a_ = r.uniform(0, 360); p = c + d*u(a_)
    if not inb(p, 30) or dist(p, l['ship']) < 100 or dist(p, l['turret'][LA]['p']) < 80: return no('se1')
    se = dict(kind='shell', p=rd(p), aim=round(a_ + 180, 2), reach=round(d, 1), period=240, phase=0.0, strong=True); l['turret'].append(se); lk = []
    for ph in range(0, 240, 6):
        se['phase'] = round(ph/60, 4); q = sweepL(l, S, 0, 4, e + 40); lk.append((q['seal_n'] > 0).mean())
    lk = V_(lk)
    if not ((lk > .15) & (lk < .5)).any(): l['turret'].pop(); return no('se2')
    i = int(np.argmin(np.abs(lk - float(os.environ.get('SEF', .3))))); se['phase'] = round(6*i/60, 4); q = sweepL(l, S, 0)
    if q['seal_n'][0] > 0 or not alive(dict(res=q['res'][:1], fr=q['fr'][:1]), e + 60): l['turret'].pop(); return no('se3')
    return True
def st_mp(r, l, S):  # 자기꼬리 행성: 밀기 뒤 길 곁 — 밀기 길이가 휘는 양을 정함(빈 맵이면 밀어도 길 모양이 안 바뀜)
    q, T = xy(l, S, 0); e = S[1] + S[2]; ks = [k for k in range(e + 10, min(len(T) - 2, e + 120)) if inb(T[k], 140)]
    if not ks: return no('mp0')
    for _ in range(8):
        k = int(r.choice(ks)); cls = int(r.integers(0, 3)); R = M.PLANET[cls][0]; p, h = side(T, k, r.choice([-1, 1])*r.uniform(R + 60, R + 170))
        if not inb(p, R + 40) or dist(p, l['ship']) < 220 or min(dist(p, t['p']) for t in l['turret']) < R + 50: no('mp1'); continue
        l['planets'] = [dict(p=rd(p), cls=cls, ab='mag', strong=True, spin=int(r.choice([-1, 1])), tail=round(h + r.uniform(-90, 90), 1))]
        q2, T2 = xy(l, S, 0)
        if not alive(q2, k + 120): no('mp2'); continue
        S2 = list(S); S2[2] = max(1, S[2]//2); T3 = xy(l, S2, 0)[1]; j = min(k + 120, len(T2) - 1, len(T3) - 1)
        if np.hypot(*(T2[j, :2] - T3[j, :2])) < 90: no('mp3'); continue
        return True
    l['planets'] = []; return no('mp4')
def st_se1(r, l, S):  # (2) 확산 봉인탄을 본 맵 1 밀기(S1) 자리에 — 터질 때 원 안이면 잠겨 블랙홀 못 감(판단 ① "폭발 전 출발")
    S1 = l['S1']; q, T = xy(l, S1, 1); ks = [k for k in range(max(8, S1[1] - 5), min(len(T) - 2, S1[1] + S1[2])) if inb(T[k], 100)]
    if not ks: return no('sf0')
    for _ in range(4):
        k = int(r.choice(ks)); c = T[k, :2] + r.uniform(-40, 40)*u(r.uniform(0, 360)); d = r.uniform(150, 280); a_ = r.uniform(0, 360); p = c + d*u(a_)
        if not inb(p, 30) or dist(p, l['ship']) < 100 or min(dist(p, t['p']) for t in l['turret']) < 80 or dist(p, l['planets'][0]['p']) < 120: no('sf1'); continue
        se = dict(kind='shell', p=rd(p), aim=round(a_ + 180, 2), reach=round(d, 1), period=240, phase=0.0, strong=True); l['turret'].append(se); best = None
        for ph in r.permutation(np.arange(0, 240, 6)):
            se['phase'] = round(ph/60, 4); q1 = sweepL(l, S1, 1, 4); c1 = (q1['res'] == 17).mean()
            if q1['res'][S1[0]//4] != 17: continue
            q2 = sweepL(l, S, 0, 4, S[1] + S[2] + 60)
            if q2['seal_n'][(S[0] % PER)//4] > 0: continue
            if best is None or c1 < best[0]: best = (c1, ph)
        if best and best[0] < .45: se['phase'] = round(best[1]/60, 4); return True
        l['turret'].pop(); no('sf2')
    return None
def st_O(r, l, S):  # 본 맵 1: 밀기 1을 다른 길이로(연료 tf) 블랙홀에, 방치 길은 안 닿게
    t1 = tk(l, 1); S1 = [S[0], max(0, S[1] + int(r.uniform(-15, 25))), int(r.uniform(.5, 1)*t1), 0, 0]; q1, T1 = xy(dict(l, fuel=l['tf']), S1, 0)
    if not alive(q1, S1[1] + S1[2] + 60): return no('O0')
    ks = [j for j in range(S1[1] + S1[2] + 15, min(len(T1) - 2, S1[1] + S1[2] + 220)) if inb(T1[j], 100)]
    if not ks: return no('O1')
    T0 = xy(dict(l, fuel=l['tf']), [S[0], 0, 0, 0, 0], 0)[1]
    for j in r.permutation(ks)[:12]:
        if np.hypot(*(T0[:, :2] - T1[j, :2]).T).min() < 260: no('Oi'); continue
        l['O_'] = rd(T1[j, :2])
        if go(l, [[s] for s in S1], 1)['res'][0] == 17 and idle(l, 1, 6) == 0: l['S1'] = S1; return True
    l.pop('O_', None); return no('O2')
def st_hu(r, l, S):  # 허리케인(답): 밀기 뒤 길 곁, 몸체는 비키고 바깥 고리가 감음
    q, T = xy(l, S, 0); e = S[1] + S[2]; ks = [k for k in range(e + 15, min(len(T) - 2, e + 160)) if inb(T[k], 110)]
    if not ks: return no('hu0')
    for _ in range(8):
        k = int(r.choice(ks)); rr = int(r.uniform(34, 50)); body = rr*M.HURR_SCALE*M.HB + M.HULL_R; ring = rr*M.HURR_RING
        p, _ = side(T, k, r.choice([-1, 1])*r.uniform(body + 12, ring - 6))
        if not inb(p, 80) or dist(p, l['ship']) < 250 or dist(p, l['O_']) < 140 or min(dist(p, t['p']) for t in l['turret']) < 90: no('hu1'); continue
        l['storm'] = [dict(p=rd(p), r=rr, strong=True, spin=int(r.choice([-1, 1])))]; q2, T2 = xy(l, S)
        if not alive(q2, k + 100): no('hu2'); continue
        j = min(k + 100, len(T) - 1, len(T2) - 1)
        if np.hypot(*(T[j, :2] - T2[j, :2])) < 60: no('hu3'); continue
        return k
    l['storm'] = []; return no('hu4')
def st_dp(r, l, S, kh):  # 강화 설치탄 → 자기꼬리 영역: 허리케인 뒤 길 위, 켜진 동안 지나야 꺾임
    q, T = xy(l, S); ks = [k for k in range(kh + 20, min(len(T) - 2, kh + 180)) if inb(T[k], 100)]
    if not ks: return no('dp0')
    for _ in range(6):
        k = int(r.choice(ks)); cc = T[k, :2] + r.uniform(-30, 30)*u(r.uniform(0, 360)); d = r.uniform(140, 260); a_ = r.uniform(0, 360); p = cc + d*u(a_)
        if not inb(p, 30) or min(dist(p, t['p']) for t in l['turret']) < 80 or dist(p, l['storm'][0]['p']) < 120: no('dp1'); continue
        hd = math.degrees(math.atan2(T[k, 3], T[k, 2]))
        dep = dict(kind='mag', r=int(r.uniform(40, 70)), tail=round(hd + r.uniform(-60, 60), 1), spin=int(r.choice([-1, 1])))
        tu = dict(kind='deploy', p=rd(p), aim=round(a_ + 180, 2), reach=round(d, 1), period=PER, phase=0.0, dep=dep, strong=True); l2 = copy.deepcopy(l); l2['turret'].append(tu)
        t0 = S[0] + k - int(r.uniform(20, 120)); tu['phase'] = round(((hit_h(tu['reach']) - t0) % PER)/60, 4); q2, T2 = xy(l2, S)
        if not alive(q2, k + 80): no('dp2'); continue
        j = min(k + 90, len(T) - 1, len(T2) - 1)
        if np.hypot(*(T[j, :2] - T2[j, :2])) < 40: no('dp3'); continue
        l['turret'].append(tu); return k
    return no('dp4')
def bad_modes(l):  # 답 없음·본 맵 1·설치 원본·설치 없음
    l3 = copy.deepcopy(l); l3['turret'][DP].pop('strong'); l4 = copy.deepcopy(l); l4['turret'].pop(DP)
    return [(l, 0), (l, 1), (l3, 2), (l4, 2)]
def st_G(r, l, S, kd):  # Goal: 흔든 입력이 모이고 나쁜 모드는 안 오는 자리
    q, T = xy(l, S); e = len(T) if q['res'][0] == 0 else int(q['fr'][0]); js = [j for j in range(kd + 15, min(e - 2, kd + 220), 3) if inb(T[j], 60) and T[j, 0] > 700]
    if not js: return no('G0')
    d_ = np.arange(-12, 13, 4); P = V_([(S[0] + a, S[1] + b, S[2] + c, 0, 0) for a in d_ for b in d_ for c in (-4, -2, 0, 2, 4)]).T; P[0] %= PER; P[1:] = np.maximum(P[1:], 0); P[2] = np.maximum(P[2], 1)
    def mind(l_, P, mode):
        qq = go(l_, list(P), mode, trace=True); x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); fr = np.arange(len(x))[:, None]; x = np.where(fr < np.where(qq['res'] > 0, qq['fr'], 9999)[None], x, 1e9)
        return V_([(np.hypot(x - T[j, 0], y - T[j, 1]).min(0) < 26).mean() for j in js])
    g0 = mind(l, P, 2); bad = np.max([mind(l_, P, m) for l_, m in bad_modes(l)], 0); v = g0 - 3*bad; j = int(np.argmax(v))
    if g0[j] < .05 or bad[j] > .05: return no('Gw')
    l['G'] = rd(T[js[j], :2])
    if go(l, [[s] for s in S])['res'][0] != 1: l.pop('G'); return no('G1')
    return True
def gen(r):
    l, S = st0(r)
    if not st_la(r, l, S): return None
    if os.environ.get('SE1'):
        if not st_mp(r, l, S) or not st_O(r, l, S) or not st_se1(r, l, S): return None
    elif not st_se(r, l, S) or not st_mp(r, l, S) or not st_O(r, l, S): return None
    kh = st_hu(r, l, S)
    if kh is None: return None
    kd = st_dp(r, l, S, kh)
    if kd is None: return None
    if go(l, [[x] for x in l['S1']], 1)['res'][0] != 17: return no('O3')
    if not st_G(r, l, S, kd): return None
    return l, S
def idle(l, mode=2, step=4): return int(np.isin(go(l, (np.arange(0, PER, step), 0, 0, 0, 0), mode, 1300)['res'], (1, 17)).sum())
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def grid(l, mode=2, Ls=None, A=np.arange(0, 151, 5), st=3):
    Ls = np.arange(0, PER, 4) if Ls is None else Ls; a, n = [x.ravel() for x in np.meshgrid(A, np.arange(2, tk(l, mode) + 1, st), indexing='ij')]
    return Ls, a, n, go(l, fl_((Ls, a, n, a*0, a*0)), mode)['res'].reshape(len(Ls), -1)
def off(l, k, it='ability_off'): l = copy.deepcopy(l); l[k[0]][k[1]]['item'] = it; return l
def orig(l, j): l = copy.deepcopy(l); l['turret'][j].pop('strong', None); return l
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(3), range(19), indexing='ij')]
def bands(l, S, mode=2, code=1):  # L·a1·N1 띠(한 밀기)
    k, i = KI; P = np.tile(V_(S, int), (len(k), 1)); P[np.arange(len(k)), k] += BD[i]; bad = (P[:, 1:3] < 0).any(1) | (P[:, 2] < 1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= PER
    q = go(l, list(P.T), mode); out = []
    for h in ((q['res'] == code) & ~bad).reshape(3, 19):
        a = b = 9
        while h[9] and a > 0 and h[a-1]: a -= 1
        while h[9] and b < 18 and h[b+1]: b += 1
        out.append(int(b-a+1) if h[9] else 0)
    return out
def score(l, cur=0.):
    Ls, a, n, R2 = grid(l, 2); w = R2 == 1; m = int(w.sum())
    if m < 10: return dict(s=m*1e-6, n=m)
    Lw = float(w.any(1).mean()); o = dict(n=m, Lw=round(Lw, 3))
    R0 = grid(l, 0)[3]; R1 = grid(l, 1)[3]; g0 = int((R0 == 1).sum()); g1 = int((R1 == 1).sum()); c1 = R1 == 17; Lc = float(c1.any(1).mean()); i2 = idle(l, 2); i1 = idle(l, 1)
    o.update(g0=g0, g1=g1, Lc=round(Lc, 3), i2=i2, i1=i1)
    E = math.exp; s = E(-8*max(0, .15 - Lw)/.15)*E(-20*max(0, Lw - .27))*min(1, m/200)**.3/(1 + g0/3)/(1 + g1/3)*E(-25*max(0, .15 - Lc))*E(-float(os.environ.get('LCK', 10))*max(0, Lc - float(os.environ.get('LCH', .35))))/(1 + i2)/(1 + i1)
    HDT = float(os.environ.get('HDT', 0))
    if HDT and l['storm']: hd_ = dist(l['storm'][0]['p'], dep_c(l['turret'][DP])) - l['storm'][0]['r']*M.HURR_RING - l['turret'][DP]['dep']['r']; o['gap'] = round(hd_); s *= E(-4*max(0, HDT - hd_)/100)  # 허리케인 고리와 설치 영역 틈(HDT px 목표)
    if s < cur: return dict(o, s=0)
    ch = {}
    for nm, l2 in (('la', orig(l, LA)), ('se', orig(l, SE)), ('dp', orig(l, DP)), ('hu', off(l, ('storm', 0)))):
        w2 = grid(l2, 2)[3] == 1; lost = float((w & ~w2).sum()/m); new = float((w2 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2)); s *= (.3 + .7*min(1, (lost + new)/.3)) if nm in ('la', 'se') else (.03 + .97*min(1, lost/.3))
    o['ch'] = ch
    if s < cur: return dict(o, s=0)
    i, j = np.where(w); V = np.stack([Ls[i], a[j], n[j], 0*i, 0*i], 1); V = V[np.random.default_rng(5).permutation(len(V))[:25]]
    bb = max((min(b), b, v.tolist()) for v in V for b in [bands(l, v.tolist())]); o['band'] = bb[1]; o['sol'] = [int(x) for x in bb[2]]; s *= .1 + .9*min(1, max(0, (bb[0] - 2)/6))**1.5; o['s'] = s; return o
def ok(l):
    T = [t['p'] for t in l['turret']]; G = l.get('G'); hp = l['storm'][0]['p'] if l['storm'] else None
    return all(inb(t, 25) for t in T) and all(dist(T[i], T[j]) > 70 for i in range(len(T)) for j in range(i)) and all(dist(t, l['ship']) > 90 for t in T) \
        and inb(l['O_'], 90) and all(inb(p['p'], 70) and dist(p['p'], l['O_']) > 200 for p in l['planets']) and (hp is None or (inb(hp, 70) and all(dist(hp, t) > 90 for t in T) and dist(hp, dep_c(l['turret'][DP])) > float(os.environ.get('HDS', 0)))) and .3 <= l['fuel'] <= .95 and l['fuel'] < l['tf'] <= 1.3 and 300 <= l['vmax'] <= 620 \
        and (G is None or (inb(G, 55) and all(dist(G, t) > 60 for t in T) and dist(G, l['O_']) > 120))
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 12))
        if k < 3:
            q = l['turret'][k]; q['phase'] = round((q['phase'] + N(0, .08*sc)) % (q['period']/60), 4)
            if r.random() < .4: q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
            if r.random() < .4: q['aim'] = round(q['aim'] + N(0, 2*sc), 2); q['reach'] = round(float(q['reach'] + N(0, 6*sc)), 1)
        elif k == 3: d = l['turret'][DP]['dep']; d['r'] = int(np.clip(d['r'] + N(0, 3*sc), 30, 80)); d['tail'] = round(d['tail'] + N(0, 6*sc), 1)
        elif k == 4: q = l['storm'][0]; q['p'] = rd(V_(q['p']) + N(0, 6*sc, 2))
        elif k == 5: l['O_'] = rd(V_(l['O_']) + N(0, 12*sc, 2))
        elif k == 6: l['vmax'] = float(round(l['vmax'] + N(0, 10*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2); l['tf'] = round(float(l['tf'] + N(0, .04*sc)), 2)
        elif k == 7: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        elif k in (8, 9): l['G'] = rd(V_(l['G']) + N(0, 12*sc, 2))
        elif k == 10: q = l['storm'][0]; q['r'] = int(np.clip(q['r'] + N(0, 2*sc), 30, 55))
        else: q = l['planets'][0]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2)); q['tail'] = round(q['tail'] + N(0, 5*sc), 1)
    return l
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); K = int(os.environ.get('TOP', 6)); ng = it = 0
    KEYS = ('gap', 'n', 'Lw', 'g0', 'g1', 'Lc', 'i2', 'i1', 'ch', 'band')
    if md == 'gen':
        C = []
        while time.time() - t0 < secs:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; o = score(l); C.append((o, l, o.get('sol', S))); print(len(C), round(o['s'], 4), {k_: o.get(k_) for k_ in KEYS}, flush=True)
        C.sort(key=lambda o: -o[0]['s']); pool = C[:K]; print('gen', ng, 'built', len(C), FAIL, round(time.time()-t0))
    else:
        pool = sorted([(score(l), l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:K]], key=lambda o: -o[0]['s'])[:K]; print([round(o[0]['s'], 4) for o in pool], round(time.time()-t0), flush=True)
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not ok(l2): continue
            o2 = score(l2, o['s'])
            if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S)); print(it, round(o2['s'], 4), {k_: o2.get(k_) for k_ in KEYS}, flush=True)
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't152i_p_{seed}.json', 'w'))
