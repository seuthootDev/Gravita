# T158a Stage 146 본 맵 생성기(이중 테서랙트 일반 2 직렬, 세 층 같은 지도). 지도 env W146·H146(기본 1600x900, INBOX 2026-12-26 00:00 ③ (A); 첫·둘째 바퀴 1024x576), MF146(기본 900). 좌표 범위는 SX·SY로 늘리고 거리 기준은 그대로.
#  [층 1] 밀리초 펄서 x 혜성 박자 출발 -> 밀기 -> 블랙홀 A   [층 2] + 웜홀(방 A 답) -> 출구 -> 용암 곁 밀기 -> 캐링턴 -> 블랙홀 B
#  [층 3] + 웜홀 + 바람 띠(방 B 답) -> 액체질소 위로 -> 반사판 앞 밀기 -> 가속 반사판 -> Goal.
# 층마다 밀기 하나: S = [[L, A, N] x 3]. mode 1·2·3 = 층, 키 'nw'(웜홀 없음)·'nb'(띠 없음)는 우회로 검사.
# python t158a_g.py <seed> <secs> -> t158a_p_<seed>.json   env: KT(후보 수) NE(다발) V0L V0H
import sys, json, time, math, copy, os, numpy as np, t158a_fast as F, sim42 as S42
W, H = int(os.environ.get('W146', 1600)), int(os.environ.get('H146', 900)); MF = int(os.environ.get('MF146', 900)); SX, SY = W/1024, H/576; FAIL = {}; PER = 240; V_ = np.array; K = int(os.environ.get('KT', 6)); NB = int(os.environ.get('NB', 4)); NC = int(os.environ.get('NC', 4)); NH = int(os.environ.get('NH', 3)); NE = int(os.environ.get('NE', 900)); LVI = float(os.environ.get('LVI', 1.0)); LVR = int(os.environ.get('LVR', 110)); LVN = int(os.environ.get('LVN', 14)); DWM = int(os.environ.get('DWM', 2)); BYP = float(os.environ.get('BYP', 0)); LVS0 = float(os.environ.get('LVS0', .2))
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return V_([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=50): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1; return None
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def comets(c):  # 혜성 흐름 -> 셋(12초, 4초 간격, 시작·끝 맵 밖)
    a = math.radians(c['tilt']); d = V_([math.sin(a), math.cos(a)])*c['up']; Lh = (H/2 + 172)/math.cos(a); v = d*2*Lh/12.0; p = V_([c['x'], H/2]) - d*Lh
    return [dict(p=tuple(np.round(p, 2).tolist()), v=tuple(np.round(v, 3).tolist()), phase=round(c['ph'] + 4*k, 3), period=12.0, **({'item': c['item']} if c.get('item') else {})) for k in range(3)]
def full(l, mode=3, nw=False, nb=False, elA=None, elB=None):
    """mode 1 = 층 1(블랙홀 A), 2 = 층 2(웜홀 + 블랙홀 B), 3 = 층 3(웜홀 + 띠, Goal). elA/elB = 틀린 요소 dict(답 대신)."""
    l = dict(l); wa = l.pop('WA', None); ha = l.pop('HA', None); hb = l.pop('HB', None); wb = l.pop('WB_', None); c = l.pop('cs', None)
    fu = l.pop('fu', [0.6, 0.6, 0.6]); l.pop('S', None); l.pop('_info', None)
    for k in ('planets', 'refl', 'wind', 'worm'): l[k] = list(l.get(k, []))
    if c: l['comet'] = comets(c)
    def add(el):
        for k, v in el.items(): l[k] = list(l.get(k, [])) + list(v)
    if mode >= 2:
        if elA is not None: add(elA)
        elif wa and not nw: l['worm'] += [dict(p=tuple(wa[0]), partner=1, off=(0., 0.)), dict(p=tuple(wa[1]), partner=-1, exit=True, off=(0., 0.))]
    if mode == 3:
        if elB is not None: add(elB)
        elif wb and not nb: l['wind'] += [wb]
    if mode == 1 and ha: l['tess'] = dict(hole=[tuple(ha)], room=None, points=[])
    if mode == 2 and hb: l['tess'] = dict(hole=[tuple(hb)], room=None, points=[])
    if mode < 3 and 'G' in l and os.environ.get('GOFF'): l.pop('G')
    l['fuel'] = fu[mode-1]
    return l
def go(l, X, mode=3, maxf=MF, **kw): return F.run(full(l, mode, **{k: kw.pop(k) for k in ('nw', 'nb', 'elA', 'elB') if k in kw}), *X, maxf=maxf, **kw)
def trc(q, e=0): return V_([(a[0][e], a[1][e], a[2][e], a[3][e]) for a in q['tr']])
def xy(l, s, mode=3, **kw): q = go(l, [[v] for v in s], mode, trace=True, **kw); return q, trc(q)
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def tk(l, m): return int(round(l['fu'][m-1]*60))
TGT = {1: 17, 2: 17, 3: 1}
def grid(l, m, sL=4, sA=6, nA=16, sN=4, **kw):  # 층 m 격자: L x A x N -> 이긴(목표 닿은) 배열 (nL, nA, nN)
    t = tk(l, m); Ls = np.arange(0, PER, sL); As = np.arange(0, nA*sA, sA); Ns = np.arange(3, t + 1, sN)
    LL, AA, NN = [x.ravel() for x in np.meshgrid(Ls, As, Ns, indexing='ij')]
    q = go(l, [LL, AA, NN], m, **kw); return (q['res'] == TGT[m]).reshape(len(Ls), len(As), len(Ns)), q
def idle(l, m, **kw): return int((go(l, [np.arange(0, PER, 2), 0, 0], m, 1400, **kw)['res'] == TGT[m]).sum())
def ens(r, l, m, s, n=NE):  # 다발: L 전체 + 밀기 근처
    t = tk(l, m); return [r.integers(0, PER, n), np.maximum(0, s[1] + r.integers(-40, 41, n)), np.clip(s[2] + r.integers(-15, 16, n), 3, t)]
def hitfrac(l, m, X, **kw): return float((go(l, X, m, **kw)['res'] == TGT[m]).mean())
def endpos(q):
    tr = q['tr']; fr = np.minimum(np.where(q['res'] > 0, q['fr'], len(tr)-1), len(tr)-1); return V_([(tr[f][0][i], tr[f][1][i]) for i, f in enumerate(fr)])
def density(l, m, X, cell=48, f0=0, **kw):  # 다발 길이 지나간 칸(칸마다 지나간 표본 수)
    q = go(l, X, m, trace=True, **kw); tr = q['tr']; n = len(X[0]); GX, GY = W//cell + 1, H//cell + 1; Dn = np.zeros((GX, GY)); alive = np.ones(n, bool)
    seen = np.zeros((n, GX, GY), bool)
    for f in range(f0, len(tr), 3):
        x, y = tr[f][0], tr[f][1]; ok = (x > 0) & (x < W) & (y > 0) & (y < H) & ((q['res'] == 0) | (q['fr'] > f)); i = np.nonzero(ok)[0]
        seen[i, (x[i]//cell).astype(int), (y[i]//cell).astype(int)] = True
    return seen.sum(0), cell
def pens(r, l, m, n=NE, a0=0, a1=60):  # 밀기 다발: L 전체 x A x N 넓게
    t = tk(l, m); return [r.integers(0, PER, n), r.integers(a0, a1 + 1, n), r.integers(3, t + 1, n)]
def place(r, l, m, key, okp, ntry=8, lo=.02, a0=0, a1=60, dil=3):
    """층 m 목표(key = 'HA'|'HB'|'G')를 밀도법으로: 밀기 다발 지나간 칸 수 - 3 x 방치 다발. 반환 (적중률, l, 대표 해법)."""
    X = pens(r, l, m, a0=a0, a1=a1); Dp, c = density(dict(l, **{key: None}) if False else l, m, X); Xi = [r.integers(0, PER, 300), np.zeros(300, int), np.zeros(300, int)]
    Di, _ = density(l, m, Xi); Dd = Di.copy()
    for _ in range(dil): E_ = Dd.copy(); E_[1:] += Dd[:-1]; E_[:-1] += Dd[1:]; E_[:, 1:] += Dd[:, :-1]; E_[:, :-1] += Dd[:, 1:]; Dd = E_
    sc = Dp/len(X[0]) - 10*Dd/300; cand = []
    for i in range(sc.shape[0]):
        for j in range(sc.shape[1]):
            p = (i*c + c/2, j*c + c/2)
            if sc[i, j] > 0 and inb(p, 55) and okp(p): cand.append((sc[i, j], p))
    if not cand: no(key + 'c')
    cand.sort(key=lambda x: -x[0]); best = None
    for _, p in cand[:ntry]:
        l2 = dict(copy.deepcopy(l), **{key: rd(p)})
        if idle(l2, m) > 0: no(key + 'i'); continue
        q = go(l2, X, m); w = q['res'] == TGT[m]; s_ = float(w.mean())
        if s_ < lo: no(key + 'l'); continue
        k = int(np.nonzero(w)[0][0]); sol = [int(X[0][k]), int(X[1][k]), int(X[2][k])]
        if best is None or s_ > best[0]: best = (s_, l2, sol)
    return best
def st0(r):
    U = r.uniform
    l = dict(ship=rd((U(60, 100)*SX, U(380, 520)*SY)), v0=rd(U(float(os.environ.get('V0L', 220)), float(os.environ.get('V0H', 290)))*u(U(-20, 5))), wb=(0, 0, W, H), margin=140.,
             vmax=float(round(U(360, 460))), planets=[], pulsar=[], geo=[], refl=[], wind=[], worm=[], fu=[round(U(.4, .8), 2), round(U(.6, .95), 2), round(U(.4, .8), 2)],
             cs=dict(x=round(U(170, 260)*SX, 1), tilt=round(U(-14, 14), 1), up=int(r.choice([-1, 1])), ph=round(U(0, 4), 2)))
    return l
def gen(r):
    U = r.uniform; sg = lambda: float(r.choice([-1, 1])); l = st0(r); info = {}
    T = xy(dict(l, cs=None), [0, 0, 0], 3)[1]
    def at(T, a, b, m=60, k0=3, ymin=0, ymax=H):
        k = [k for k in range(k0, len(T)-2) if a < T[k, 0] < b and ymin < T[k, 1] < ymax and inb(T[k], m)]; return int(r.choice(k)) if k else None
    # 1) 밀리초 펄서: 출발 길 곁(박자 출발 문)
    best = None
    for _ in range(K):
        k = at(T, 190*SX, 330*SX)
        if k is None: continue
        l2 = copy.deepcopy(l); l2['pulsar'] = [dict(p=rd(side(T, k, sg()*U(150, 220))[0]), on=float(r.choice([.5, 1.])), off=1.0, phase=round(U(0, 1), 2), strong=True)]
        if not inb(l2['pulsar'][0]['p'], 40): continue
        X = ens(r, l2, 3, [0, 0, 0]); X[1] *= 0; X[2] *= 0; q = go(l2, X, 3, trace=True); e = endpos(q); s = float(((e[:, 0] > 420*SX) | (q['res'] == 0)).mean())
        if .25 <= s <= .8 and (best is None or s > best[0]): best = (s, l2)
    if not best: return no('pu')
    info['pu'] = round(best[0], 2); l = best[1]; T = xy(dict(l, cs=None), [0, 0, 0], 3)[1]
    # 2) 바탕 천체를 먼저: 행성 M(가운데 아래) · 용암(위 길) · 캐링턴(위 오른쪽). 웜홀·블랙홀은 그 뒤 다발이 가는 곳에.
    pu = l['pulsar'][0]['p']; sh = l['ship']
    def far(p, d=150): return all(dist(p, q['p']) > d for q in l['planets']) and dist(p, pu) > d and dist(p, sh) > 220
    base_pl = list(l['planets'])
    for _att in range(8):
        l['planets'] = list(base_pl)
        for _ in range(20):
            pm = (U(520, 820)*SX, U(260, 470)*SY)
            if far(pm, 170): break
        else: continue
        l['planets'].append(dict(p=rd(pm), cls=1))
        pl = (-999, -999)
        for _ in range(20):
            pg = (U(560, 920)*SX, U(80, 250)*SY)
            if dist(pg, pl) > 150 and dist(pg, pm) > 160: break
        else: continue
        l['geo'] = [dict(p=rd(pg), r=round(U(60, 95), 1), flip=float(r.choice([2.0, 4.0])), phase=round(U(0, 4), 2), strong=True)]
        X = pens(r, l, 3, 600); q = go(dict(l, cs=None), X, 3, nw=True, nb=True, trace=True)
        if float(((q['res'] == 0) | (q['fr'] > 150)).mean()) >= .3: break
        no('m2')
    else: return None
    # 3) 웜홀 입구: 층 2 다발(웜홀 없음)이 많이 지나는 가운데 칸 + 출구(위 왼쪽, 지나는 방향 그대로 맵 안 450px)
    Dn, c = density(dict(l, cs=None), 3, X, nw=True, nb=True)
    cand = [(Dn[i, j], (i*c + c/2, j*c + c/2)) for i in range(Dn.shape[0]) for j in range(Dn.shape[1]) if 360*SX < i*c + c/2 < 660*SX and 220*SY < j*c + c/2 < 520*SY]
    cand = [x for x in cand if x[0] > .1*len(X[0]) and all(dist(x[1], p['p']) > S42.PLANET[p['cls']][0] + 60 for p in l['planets'])]
    if not cand: return no('wa0')
    cand.sort(key=lambda x: -x[0]); Ue = V_(cand[int(r.integers(0, min(4, len(cand))))][1])
    T = trc(q, int(np.argmin([min(np.hypot(q['tr'][f][0][i] - Ue[0], q['tr'][f][1][i] - Ue[1]) for f in range(0, len(q['tr']), 2)) for i in range(60)])))
    kk = int(np.argmin(np.hypot(*(T[:, :2] - Ue).T))); d = T[kk, 2:4]/max(1e-6, np.hypot(*T[kk, 2:4])); E = None
    for _ in range(40):
        cc = V_([U(280, 720)*SX, U(60, 516)*SY])
        if cc[0] < l['cs']['x'] + 110 + abs(math.tan(math.radians(l['cs']['tilt'])))*300: continue
        if dist(Ue, cc) < 220 or dist(cc, pu) < 120 or dist(cc, l['geo'][0]['p']) < l['geo'][0]['r'] + 40 or not all(dist(cc, p['p']) > S42.PLANET[p['cls']][0] + 70 for p in l['planets']): continue
        pts = cc[None] + d[None]*np.arange(0, 350, 20)[:, None]
        if all(inb(p, 40) for p in pts): E = cc; break
    if E is None: return no('wa1')
    l['WA'] = [rd(Ue), rd(E)]
    def stageB(l, info):
        # 3b) 용암: 출구 뒤 곧은 길이 열 영역을 지나게(느린 방치 배는 HEAT, 민 배만 지나감 — 판단 ③)
        Lw_ = [L for L in range(0, PER, 8)]; qq = go(dict(l, cs=None), [V_(Lw_), 0, 0], 2); Lw_ = [L for L, w in zip(Lw_, qq['warped']) if w > 0]
        if not Lw_: return no('lv0')
        q0 = go(dict(l, cs=None), [V_(Lw_[:20]), 0, 0], 2, trace=True)
        kw0 = [next((f for f in range(len(q0['tr'])) if math.hypot(q0['tr'][f][0][i] - E[0], q0['tr'][f][1][i] - E[1]) < 30), None) for i in range(len(Lw_[:20]))]
        kw0 = [x for x in kw0 if x is not None]
        if not kw0: return no('lvk')
        kL = int(np.median(kw0)); XL = pens(r, l, 2, 300, a0=max(0, kL - 15), a1=kL + 45)  # 판단 ③ 다발 = 출구 곁 밀기(블랙홀 B 단계 X2와 같은 틀)
        ok_ = None
        for _ in range(LVN):
            cl = int(r.choice([0, 1])); R_ = S42.PLANET[cl][0]; c0 = E + d*U(110, 330); sd = float(r.choice([-1, 1])); nv = V_([-d[1], d[0]])*sd
            if not inb(c0 + nv*(R_ + 60), R_ + 30): continue
            for off in np.arange(R_ + 18, R_ + LVR, 4):
                pl = c0 + nv*off
                if dist(pl, Ue) < 160 or any(dist(pl, q['p']) < 150 for q in l['planets']) or dist(pl, pu) < 150 or dist(pl, l['geo'][0]['p']) < 100: break
                l2 = dict(l, planets=l['planets'] + [dict(p=rd(pl), cls=cl, ab='fire', strong=True)])
                qi = go(dict(l2, cs=None), [V_(Lw_[:6]), 0, 0], 2, 1000)
                if (qi['res'] == 8).mean() < LVI: continue
                qp = go(dict(l2, cs=None), XL, 2, 1000); sv = float(((qp['res'] != 8) & (qp['res'] != 2)).mean())
                if not (LVS0 <= sv <= .8): no('lvs'); continue
                ok_ = pl; break
            if ok_ is not None: break
        if ok_ is None: return no('lv1')
        pl = ok_
        l['planets'].append(dict(p=rd(pl), cls=cl, ab='fire', strong=True))
        return l, [], pl, cl, Lw_[0]
    def holes(l, info, pl):
        S = []
        # 4) 블랙홀 A(층 1)
        best = place(r, l, 1, 'HA', lambda p: dist(p, l['G']) > 150 and all(dist(p, f_['p']) > 90 for f_ in l['refl']) and p[0] > Ue[0] + 60 and p[1] > 160*SY and dist(p, Ue) > 140 and min(dist(p, q['p']) for q in l['planets']) > 110, ntry=int(os.environ.get('HAT', 16)), a1=int(os.environ.get('HAA', 100)))
        if not best: return no('ha4')
        info['ha'] = round(best[0], 2); l = best[1]; S.append(best[2])
        # 5) 블랙홀 B(층 2, 위쪽): 웜홀 없이는 0
        q2 = go(dict(l, cs=None), [np.arange(0, PER, 4), 0, 0], 2, trace=True); w2 = q2['warped'] > 0
        if w2.mean() < .3: return no('ex0')
        kws = [next((f for f in range(len(q2['tr'])) if math.hypot(q2['tr'][f][0][i] - E[0], q2['tr'][f][1][i] - E[1]) < 30), None) for i in np.nonzero(w2)[0][:20]]
        kws = [x for x in kws if x is not None]
        if not kws: return no('ex2')
        k0 = int(np.median(kws))
        if os.environ.get('DUMP'): json.dump(l, open('_t158a_dump.json', 'w')); json.dump(dict(k0=k0, S=S, E=list(map(float, E)), pl=list(map(float, pl))), open('_t158a_dump2.json', 'w'))
        X2 = pens(r, l, 2, 500, a0=max(0, k0 - 15), a1=k0 + 45); Dp, c = density(dict(l, cs=None), 2, X2, f0=k0 + 5); Xn = pens(r, l, 2, 400); best = None
        Dw, _ = density(dict(l, cs=None), 2, Xn, nw=True)
        for _ in range(0): E_ = Dw.copy(); E_[1:] += Dw[:-1]; E_[:-1] += Dw[1:]; E_[:, 1:] += Dw[:, :-1]; E_[:, :-1] += Dw[:, 1:]; Dw = E_
        for i in range(Dp.shape[0]):
            for j in range(Dp.shape[1]):
                p = (i*c + c/2, j*c + c/2)
                if Dw[i, j] > DWM: continue
                if dist(p, E) < dist(pl, E) + 120 or dist(p, pl) < 240 or dist(p, l['ship']) < 260: continue
                if Dp[i, j] < 3 or not inb(p, 55) or dist(p, l['HA']) < 200 or dist(p, l['G']) < 150 or any(dist(p, f_['p']) < 90 for f_ in l['refl']) or dist(p, Ue) < 180 or dist(p, E) < 120 or min(dist(p, q['p']) for q in l['planets']) < 110: continue
                l2 = dict(l, HB=rd(p))
                q = go(l2, X2, 2); w = q['res'] == 17; s_ = float(w.mean())
                if s_ < .02 or (best and s_ <= best[0]): continue
                if idle(l2, 2) > 0: no('HBi'); continue
                if (go(l2, Xn, 2, nw=True)['res'] == 17).mean() > BYP or idle(l2, 2, nw=True) > 0: no('hb5'); continue
                k = int(np.nonzero(w)[0][0]); best = (s_, l2, [int(X2[0][k]), int(X2[1][k]), int(X2[2][k])])
        if not best: return no('hb3')
        s_, l, s2 = best
        info['hb'] = round(s_, 2); S.append(s2)
        if 'G' in l and ((go(l, pens(r, l, 1, 300), 1)['res'] == 1).any() or (go(l, X2, 2)['res'] == 1).any()): return no('hg12')
        return l, S
    def stageC(l, info, pl, cl, Lw0):
        S = [None, [Lw0]]
        # 5) 층 3: 출구 뒤 바람 띠(용암 열을 비켜 감) -> 액체질소 서리 곁 -> 반사판 앞 밀기 -> 가속 반사판 -> Goal(격자 탐색)
        T3 = xy(dict(l, cs=None), [S[1][0], 0, 0], 3)[1]; ke = next((f for f in range(len(T3)) if dist(T3[f], E) < 30), None)
        if ke is None: return no('wb0')
        best = None
        for _ in range(K):
            h = math.degrees(math.atan2(d[1], d[0])); cen = E + d*U(50, 150); ang = h + float(r.choice([-1, 1]))*U(50, 110)
            wb = dict(p=rd(cen), size=[int(U(130, 200)), int(U(80, 120))], ang=round(((ang + 180) % 360) - 180, 1), acc=120.0)
            if not inb(cen, 70) or dist(cen, pl) < S42.PLANET[cl][0] + 90: no('wb1'); continue
            l2 = copy.deepcopy(l); l2['WB_'] = wb; Tw = xy(dict(l2, cs=None), [S[1][0], 0, 0], 3)[1]; Tn = xy(dict(l2, cs=None), [S[1][0], 0, 0], 3, nb=True)[1]
            jn = min(ke + 90, len(Tw)-1, len(Tn)-1)
            if jn < ke + 40 or dist(Tw[jn], Tn[jn]) < 70: no('wb2'); continue
            ks = [j for j in range(ke + 30, min(len(Tw)-2, ke + 200)) if inb(Tw[j], 70)]
            if len(ks) < 10: no('ln0'); continue
            jj = int(r.choice(ks)); c2 = int(r.choice([0, 1])); R2 = S42.PLANET[c2][0]; IZ_ = (R2 + S42.FROST_MARGIN)*S42.STRONG_ZONE
            ln = dict(p=rd(side(Tw, jj, float(r.choice([-1, 1]))*U(R2 + 40, max(R2 + 45, IZ_ + 10)))[0]), cls=c2, ab='ice', strong=True)
            if not inb(ln['p'], R2 + 25) or min(dist(ln['p'], q['p']) for q in l2['planets']) < 140 or dist(ln['p'], pu) < 140: no('ln1'); continue
            l2['planets'] = l2['planets'] + [ln]
            X3 = pens(r, l2, 3, 500, a0=ke, a1=ke + 90); q = go(dict(l2, cs=None), X3, 3, trace=True)
            al = (q['res'] == 0) | (q['fr'] > ke + 120)
            if al.mean() < .1: no('ln2'); continue
            i0 = int(r.choice(np.nonzero(al)[0])); Tp = trc(q, i0); e0 = X3[1][i0] + X3[2][i0]
            ks = [j for j in range(e0 + 10, len(Tp)-2) if inb(Tp[j], 70) and dist(Tp[j], ln['p']) > R2 + 50]
            if not ks: no('rf0'); continue
            j = int(r.choice(ks)); hh = math.atan2(Tp[j, 3], Tp[j, 2]); aa = hh + math.pi/2 + float(r.choice([-1, 1]))*math.radians(U(25, 60))
            l2['refl'] = [dict(p=rd(Tp[j, :2] + 8*V_([math.cos(hh), math.sin(hh)])), ang=round(aa, 3), len=float(round(U(90, 140))), boost=True)]
            q = go(dict(l2, cs=None), X3, 3, trace=True)
            if (q['bounces'] > 0).mean() < .05: no('rf1'); continue
            Dp, c = density(dict(l2, cs=None), 3, X3, f0=ke + 5); Xn = pens(r, l2, 3, 400, a0=0, a1=ke + 90)
            for i in range(Dp.shape[0]):
                for j2 in range(Dp.shape[1]):
                    p = (i*c + c/2, j2*c + c/2)
                    if Dp[i, j2] < 3 or not inb(p, 55) or dist(p, l2['refl'][0]['p']) < 80 or min(dist(p, q_['p']) for q_ in l2['planets']) < 95 or dist(p, Ue) < 150 or dist(p, E) < 100 or dist(p, l['ship']) < 260: continue
                    l3 = dict(l2, G=rd(p)); q = go(l3, X3, 3); w = (q['res'] == 1) & (q['bounces'] > 0); s_ = float(w.mean())
                    if s_ < .02 or (best and s_ <= best[0]): continue
                    if idle(l3, 3) > 0: no('gi'); continue
                    if (go(l3, Xn, 3, nb=True)['res'] == 1).any() or (go(l3, Xn, 3, nw=True)['res'] == 1).any() or idle(l3, 3, nb=True) > 0: no('gb'); continue
                    if (go(l3, pens(r, l3, 1, 300), 1)['res'] == 1).any() or (go(l3, pens(r, l3, 2, 300, a0=0, a1=ke + 60), 2)['res'] == 1).any(): no('g12'); continue
                    k = int(np.nonzero(w)[0][0]); best = (s_, l3, [int(X3[0][k]), int(X3[1][k]), int(X3[2][k])])
        if not best: return no('g4')
        info['g'] = round(best[0], 2); return best[1], best[2]
    lA = copy.deepcopy(l); iA = dict(info)  # 셋째 바퀴 순서: 용암 -> 층 3(띠·액체질소·반사판·Goal) -> 블랙홀 A·B(층 3 요소가 층 1·2 길도 휘므로 마지막)
    for _b in range(NB):
        info = dict(iA); rB = stageB(copy.deepcopy(lA), info)
        if rB is None: continue
        FAIL['B_ok'] = FAIL.get('B_ok', 0) + 1
        for _c in range(NC):
            iC = dict(info); rC = stageC(copy.deepcopy(rB[0]), iC, rB[2], rB[3], rB[4])
            if rC is None: continue
            FAIL['C_ok'] = FAIL.get('C_ok', 0) + 1
            for _h in range(NH):
                iH = dict(iC); rH = holes(copy.deepcopy(rC[0]), iH, rB[2])
                if rH is None: continue
                l, S = rH; S.append(rC[1]); l['_info'] = iH; l['S'] = S; return l
    return None
NAm = {1: 20, 2: 36, 3: 36}; FS = float(os.environ.get('FS', .5))  # 셋째 바퀴: 층 2·3 해법 A는 웜홀 출구 뒤(100~170f)라 격자 A를 0..210까지
def score(l):
    o = {}; ws = []
    for m in (1, 2, 3):
        w, _ = grid(l, m, nA=NAm[m]); Lw = float(w.any((1, 2)).mean()); dens = float(w.mean()); o[f'L{m}'] = round(Lw, 3); o[f'd{m}'] = round(dens, 4); ws.append(w)
    o['g12'] = [int(grid(l, 1, nA=NAm[1])[0].sum() if 'G' not in l else (grid(l, 1, nA=NAm[1])[1]['res'] == 1).sum()), int((grid(l, 2, nA=NAm[2])[1]['res'] == 1).sum())]
    o['nw'] = [int(grid(l, 2, nw=True, nA=NAm[2])[0].sum()), int(grid(l, 3, nw=True, nA=NAm[3])[0].sum())]; o['nb'] = int(grid(l, 3, nb=True, nA=NAm[3])[0].sum())
    o['idle'] = [idle(l, m) for m in (1, 2, 3)]
    fit = lambda x, lo, hi: 1.0 if lo <= x <= hi else max(0.02, 1 - abs(x - (lo if x < lo else hi))/FS)
    s = 1.0
    for m in (1, 2, 3): s *= fit(o[f'L{m}'], .15, .27)*min(1, o[f'd{m}']/.03)
    tot3 = max(1, ws[2].sum()); s *= 1/(1 + 20*(o['nb'] + o['nw'][1])/tot3)*1/(1 + 20*o['nw'][0]/max(1, ws[1].sum()))*(.2 if sum(o['idle']) else 1)*(.2 if sum(o['g12']) else 1)
    if INV:  # 셋째 바퀴: 강화 -> 원본(반사판은 가속 끔) 이긴 칸 변화 >= 0.3(층별, 관여)
        def chg(f, m):
            l2 = copy.deepcopy(l); f(l2); w2 = grid(l2, m, nA=NAm[m])[0]; return float((w2 ^ ws[m-1]).sum()/max(1, ws[m-1].sum()))
        o['ch'] = [round(chg(f, m), 2) for f, m in INVF]
        for c_ in o['ch']: s *= min(1., .1 + c_/.3)
    o['s'] = round(s, 4); return o
def _ns(k):
    def f(l):
        for p in l['planets']:
            if p.get('ab') == k: p['strong'] = False
    return f
INV = int(os.environ.get('INV', 0)); INVF = [(lambda l: l['pulsar'][0].__setitem__('strong', False), 1), (_ns('fire'), 2), (lambda l: l['geo'][0].__setitem__('strong', False), 2), (_ns('ice'), 3), (lambda l: l['refl'][0].__setitem__('boost', False), 3)]
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); C = []; ng = 0
    while time.time() - t0 < secs:
        ng += 1; l = gen(r)
        if not l: continue
        o = score(l); o['info'] = l['_info']; C.append((o, l, l['S']))
        print('built', round(time.time() - t0), o, flush=True)
    C.sort(key=lambda x: -x[0]['s']); print('gen', ng, 'built', len(C), FAIL, round(time.time() - t0))
    json.dump(C[:8], open(f't158a_p_{seed}.json', 'w'))
