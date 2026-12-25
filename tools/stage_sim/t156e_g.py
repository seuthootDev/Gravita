# T156e Stage 145 퍼즐 생성기 "세 박자를 다 넘겨야": 연사(strong laser 240) × 극저온(strong freeze 240) × 역중력건(strong gun 240 → 행성 L) 박자 출발
#  → 뒤집힌 L 곁 밀기 1(탱크 대부분) → 거대 요정 급유 → 청색 거성 코로나 밖 → 혜성 흐름 틈에 밀기 2 → 가속 반사판 → 길 입구 임시 Goal(도착 속력 >= VG).
# 다발 방식(t156a_g2): 요소마다 후보 K개 중 넓은 조작 다발이 가장 많이 살아 지나가는 자리. 묶음 = t156b_fast(PER 720: 포대 240 · 혜성 720).
# planets = [L(cls 2), 거대 요정]. turret = [연사, 극저온, 역중력건]. sun = [청색 거성]. refl = [가속]. cs = 혜성 흐름. S = [L, a1, N1, g, N2].
# python t156e_g.py gen <seed> <secs> | opt <seed> <secs> <in.json..> → t156e_p_<seed>.json   env: VG(도착 속력, 435) · KT · NE · PW(퍼즐 폭 1400)
import sys, json, time, math, copy, os, numpy as np, t156b_fast as F, sim42 as S42
W, H = int(os.environ.get('PW', 1400)), 756; MF = 900; FAIL = {}; PER = F.PER; V_ = np.array; VG = float(os.environ.get('VG', 435))
K = int(os.environ.get('KT', 6)); GEO = bool(os.environ.get('GEO')); G2 = os.environ.get('ORD') == 'G2'; NE = int(os.environ.get('NE', 900)); LA, CR, GN = 0, 1, 2; PL, SP = 0, 1
def rd(p): return (round(float(p[0]), 1), round(float(p[1]), 1))
def u(d): return V_([math.cos(math.radians(d)), math.sin(math.radians(d))])
def inb(p, m=60): return m < p[0] < W - m and m < p[1] < H - m
def no(t): FAIL[t] = FAIL.get(t, 0) + 1; return None
def dist(a, b): return math.hypot(a[0]-b[0], a[1]-b[1])
def tk(l): return int(round(l['fuel']*60))
def full(l):
    l = dict(l); c = l.pop('cs', None); l.pop('G_', None)
    if c:
        a = math.radians(c['tilt']); d = V_([math.sin(a), math.cos(a)])*c['up']; Lh = (H/2 + 172)/math.cos(a); T = 12.0; v = d*2*Lh/T; p = V_([c['x'], H/2]) - d*Lh
        l['comet'] = [dict(p=tuple(np.round(p, 2).tolist()), v=tuple(np.round(v, 3).tolist()), phase=round(c['ph'] + 4*k, 3), period=T, **({'item': c['item']} if c.get('item') else {})) for k in range(3)]
    return l
def go(l, X, maxf=MF, **kw): return F.run(full(l), *X, maxf=maxf, **kw)
def trc(q, e=0): return V_([(a[0][e], a[1][e], a[2][e], a[3][e]) for a in q['tr']])
def xy(l, S, maxf=MF): q = go(l, [[s] for s in S], maxf, trace=True); return q, trc(q)
def side(T, k, off): h = math.atan2(T[k, 3], T[k, 2]); return T[k, :2] + off*V_([-math.sin(h), math.cos(h)]), math.degrees(h)
def hd(T, k): return math.degrees(math.atan2(T[k, 3], T[k, 2]))
def ens(r, l, S, stage, n=NE):  # 다발: L 전체 + 조작 근처
    t = tk(l); I = lambda c, w, lo=0: np.maximum(lo, c + r.integers(-w, w + 1, n))
    X = [r.integers(0, PER, n), I(S[1], 30), np.clip(I(S[2], 10, 2), 2, t), I(S[3], 40), np.clip(I(S[4], 10, 2), 2, t)]
    if stage < 1: X[1] *= 0; X[2] *= 0
    if stage < 2: X[3] = X[3]*0 + 600; X[4] *= 0
    return X
def surv(l, X, xth, need=None):
    q = go(l, X, trace=True); tr = q['tr']; fr = np.minimum(np.where(q['res'] > 0, q['fr'], len(tr)-1), len(tr)-1)
    xs = V_([tr[f][0][i] for i, f in enumerate(fr)]); a = (xs > xth) | (q['res'] == 1)
    if need: a &= q[need] > 0
    return float(a.mean())
def at(r, T, a, b, m=80, k0=3):
    k = [k for k in range(k0, len(T)-2) if a < T[k, 0] < b and inb(T[k], m)]; return int(r.choice(k)) if k else None
def pts(l): return [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [s['p'] for s in l.get('sun', [])]
def clear(l, p, d=110): return all(dist(p, q) > d for q in pts(l)) and dist(p, l['ship']) > 130
def gen(r):
    U = r.uniform; sg = lambda: float(r.choice([-1, 1]))
    l = dict(ship=rd((U(70, 110), U(220, 540))), v0=rd(U(220, 290)*u(U(-20, 20))), wb=(0, 0, W, H), fuel=round(U(.3, .5), 2), margin=160., vmax=float(round(U(450, 480))),
             planets=[], turret=[], sun=[], refl=[]); S = [0, 0, 0, 600, 0]; info = []
    def best(make, xth, stage, lo, hi=1.01, need=None):
        B = None
        for _ in range(K):
            c = make()
            if c is None: continue
            l2, S2 = c; s = surv(l2, ens(r, l2, S2, stage), xth, need)
            if lo <= s <= hi and (B is None or s > B[0]): B = (s, l2, S2)
        return B
    def step(nm, make, xth, stage, lo, hi=1.01, need=None):
        nonlocal l, S
        B = best(make, xth, stage, lo, hi, need)
        if not B: return no(nm)
        _, l, S = B; info.append(round(B[0], 2)); return True
    T = xy(l, S)[1]
    def mk_tur(kind, a0, a1_):  # 출발 직선을 가로지르는 포대(연사 = 죽음, 극저온 = 멈춤 + 서리)
        def f():
            k = at(r, T, a0, a1_, 100)
            if k is None: return None
            h = hd(T, k); a_ = h + sg()*U(50, 130); d = U(150, 250); p = T[k, :2] + d*u(a_)
            if not inb(p, 30) or not clear(l, p, 90): return None
            l2 = copy.deepcopy(l); tu = dict(kind=kind, p=rd(p), aim=round(a_ + 180, 2), reach=round(d + U(40, 110), 1), period=240, phase=round(U(0, 4), 3), strong=True); l2['turret'].append(tu); return l2, list(S)
        return f
    if not step('la', mk_tur('laser', 140, 330), 450, 0, .45, .8): return None
    T = xy(l, S)[1]
    if not step('cr', mk_tur('freeze', 260, 460), 520, 0, .3, .85): return None
    q, T = xy(l, S)
    def mk_L():  # 행성 L 곁 + 역중력건: 원본 L이면 끌려 떨어짐, 뒤집힌 동안 밀기 1
        k = at(r, T, 450, 680, 130, 20)
        if k is None: return None
        p, _ = side(T, k, sg()*U(100, 170))
        if not inb(p, 80) or not clear(l, p, 150): return None
        for _ in range(12):
            d = U(150, 240); gp = V_(p) + d*u(U(0, 360))
            if inb(gp, 30) and np.hypot(*(T[:k + 40, :2] - gp).T).min() > 90 and clear(l, gp, 80): break
        else: return None
        l2 = copy.deepcopy(l); l2['planets'] = [dict(p=rd(p), cls=2)]
        l2['turret'].append(dict(kind='gun', p=rd(gp), aim=round(math.degrees(math.atan2(p[1] - gp[1], p[0] - gp[0])), 2), reach=round(d - 66, 1), period=240, phase=round(U(0, 4), 3), target=PL, up=False, strong=True))
        S2 = list(S); S2[1] = max(0, k - int(U(10, 50))); S2[2] = int(U(.7, 1.0)*tk(l)); return l2, S2
    if not step('L', mk_L, 760, 1, .2, .85): return None
    q, T = xy(l, S)
    def mk_spr():
        k = at(r, T, 700, 950, 90, S[1] + S[2])
        if k is None: return None
        c = int(r.choice([0, 1])); b = S42.PLANET[c][0]; p, _ = side(T, k, sg()*U(b + 45, S42.PLANET[c][1] - 35)); fan = math.degrees(math.atan2(T[k, 1]-p[1], T[k, 0]-p[0]))
        if not inb(p, b + 30) or not clear(l, p, 150): return None
        l2 = copy.deepcopy(l); l2['planets'].append(dict(p=rd(p), cls=c, ab='sprite', fan=round(fan, 1), strong=True)); return l2, list(S)
    if not step('spr', mk_spr, 1000, 1, .25*info[-1], need='sprite_f'): return None
    q, T = xy(l, S)
    def mk_gi():  # 청색 거성: 길 곁, 코로나 밖을 스침
        k = at(r, T, *((980, 1200) if G2 else (850, 1150)), 100, S[1] + S[2] + (S[3] if G2 else 0))
        if k is None: return None
        p, _ = side(T, k, sg()*U(230, 380))
        if not (130 < p[0] < W - 130 and 130 < p[1] < H - 130) or not clear(l, p, 260): return None
        l2 = copy.deepcopy(l); l2['sun'] = [dict(p=rd(p), strong=True, phase=round(U(0, 4), 2))]; return l2, list(S)
    if not G2 and not step('gi', mk_gi, 1150, 1, .15*info[-1], .97*info[-1]): return None
    q, T = xy(l, S)
    def mk_cs():  # 혜성 흐름 + 밀기 2 시작(급유 뒤)
        sf = [i for i in range(len(T)) if (760 < T[i, 0] < 990 if G2 else 950 < T[i, 0] < 1200)]
        if not sf: return None
        k = int(r.choice(sf)); l2 = copy.deepcopy(l); l2['cs'] = dict(x=round(float(T[k, 0] + U(-30, 30)), 1), tilt=round(U(-20, 20), 1), up=int(sg()), ph=round(U(0, 12), 2))
        e1 = S[1] + S[2]; S2 = list(S); S2[3] = max(5, k - e1 - int(U(-10, 40))); S2[4] = int(U(.5, 1.0)*tk(l)); return l2, S2
    if not step('cs', mk_cs, 1000 if G2 else 1250, 2, .12*info[-1], .9*info[-1]): return None
    q, T = xy(l, S)
    if G2:  # 밀기 2 뒤 거성: 속력 차이를 방향 차이로
        if not step('gi', mk_gi, 1200, 2, .15*info[-1], .97*info[-1]): return None
        q, T = xy(l, S)
    def mk_rf():
        k = at(r, T, 1120, 1320, 70, S[1] + S[2] + S[3])
        if k is None: return None
        h = math.atan2(T[k, 3], T[k, 2]); a = h + math.pi/2 + sg()*math.radians(U(25, 60))
        l2 = copy.deepcopy(l); l2['refl'] = [dict(p=rd(T[k, :2] + 8*V_([math.cos(h), math.sin(h)])), ang=round(a, 3), len=round(U(90, 150)), boost=True)]
        e = [V_(l2['refl'][0]['p']) + s*l2['refl'][0]['len']/2*V_([math.cos(a), math.sin(a)]) for s in (-1, 1)]
        if not all(inb(x, 20) for x in e): return None
        if GEO and xy(l2, S[:4] + [0])[0]['bounces'][0] > 0: return no('rfg')  # 밀기 2 없으면 반사판을 비껴감
        for S2, need_hi in (((S, True), (S[:4] + [0], False)) if os.environ.get('RFV') else ()):  # 밀기 2가 있어야 튕긴 뒤 >= VG
            q2, T2 = xy(l2, S2)
            if q2['bounces'][0] == 0: return None if need_hi else (l2, list(S))
            v = math.hypot(*T2[min(len(T2) - 1, int(q2['bounce_f'][0]) + 2), 2:])
            if need_hi and v < VG + 5: return no('rfv')
            if not need_hi and v > VG - float(os.environ.get('VM2', 25)): return no('rf2_%d' % (v//20*20))
        return l2, list(S)
    if not step('rf', mk_rf, 1330, 2, .1*info[-1], need='bounces'): return None
    l['_info'] = info; return l, S
def fl_(X): return [np.repeat(X[0], len(X[1]))] + [np.tile(x, len(X[0])) for x in X[1:]]
def z(X, i): X = list(X); X[i] = X[i]*0; return X
def spd(l, P, w):  # 이긴 입력만 trace → 도착 속력
    i = np.where(w)[0]; v = np.zeros(len(w))
    for c0 in range(0, len(i), 3000):
        j = i[c0:c0 + 3000]; q = go(l, [np.asarray(p)[j] for p in P], trace=True); x = V_([t[2] for t in q['tr']]); y = V_([t[3] for t in q['tr']])
        f = np.clip(q['fr'], 1, len(x)) - 1; n = np.arange(len(j)); v[j] = np.hypot(x[f, n], y[f, n])
    return v
def win(l, P, rs=False):
    P = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, int)) for x in P])]; q = go(l, P); w = q['res'] == 1; w &= spd(l, P, w) >= VG; return (w, q) if rs else w
def samples(l, S, n=7200, seed=7, nL=40):
    r = np.random.default_rng(seed); Ls = np.arange(nL)*PER//nL; m = n//nL; t = tk(l); I = lambda a, b: r.integers(max(0, int(a)), max(1, int(b)), m); h = m//2
    return [Ls, np.r_[I(S[1]-40, S[1]+50)[:h], I(0, 200)[h:]], I(2, t + 1), np.r_[I(S[3]-60, S[3]+70)[:h], I(0, 300)[h:]], I(2, t + 1)]
def W2(l, X): return win(l, fl_(X)).reshape(len(X[0]), -1)
def W2r(l, X): return (go(l, fl_(X))['res'] == 1).reshape(len(X[0]), -1) if GEO else W2(l, X)
def goal(l, S):  # 기본 길 위 반사판 뒤, 도착 >= VG, 다발이 모이고 밀기 하나 빼기·방치는 안 오는 자리
    q, T = xy(l, S); e = len(T) if q['res'][0] == 0 else int(q['fr'][0]); kr = int(q['bounce_f'][0]) if q['bounces'][0] > 0 else None
    if kr is None: return no('Gb')
    js = [j for j in range(kr + 4, min(e - 2, kr + 90), 3) if inb(T[j], 60) and T[j, 0] > 1150 and math.hypot(*T[j, 2:]) >= VG]
    if not js: return no('G0')
    X = samples(l, S, 2400, 5, 24); P = fl_(X)
    def mind(l_, P, rawv=False):
        qq = go(l_, P, trace=True); x = V_([t_[0] for t_ in qq['tr']]); y = V_([t_[1] for t_ in qq['tr']]); vx = V_([t_[2] for t_ in qq['tr']]); vy = V_([t_[3] for t_ in qq['tr']])
        fr = np.arange(len(x))[:, None]; ok_ = (fr < np.where(qq['res'] > 0, qq['fr'], 9999)[None]) & ((np.hypot(vx, vy) >= VG) | (GEO and rawv)); x = np.where(ok_, x, 1e9)
        return V_([(np.hypot(x - T[j, 0], y - T[j, 1]).min(0) < 26).mean() for j in js])
    g0 = mind(l, P); bad = np.max([mind(l, fl_(z(X, 2))), mind(l, fl_(z(X, 4)), True), mind(l, fl_([X[0]] + [np.zeros(1, int)]*4))], 0); v = g0 - 3*bad; o = np.argsort(-v)
    for i in o[:4]:
        if g0[i] < .01 or bad[i] > .3*g0[i]: continue
        l['G'] = rd(T[js[i], :2])
        if win(l, [[x] for x in S])[0]: return True
    l.pop('G', None); return no('Gw')
def idle(l): return int(win(l, [np.arange(0, PER, 4), 0, 0, 600, 0]).sum())
BD = np.arange(-9, 10); KI = [x.ravel() for x in np.meshgrid(range(5), range(19), indexing='ij')]
def bands(l, S):  # 뒤 조작은 절대 프레임 고정(a1·N1을 흔들면 g를 반대로)
    k, i = KI; P = np.tile(V_(S, int), (len(k), 1)); d = BD[i]; P[np.arange(len(k)), k] += d; mv = (k == 1) | (k == 2); P[mv, 3] -= d[mv]; bad = (P[:, 1:] < 0).any(1) | (P[:, 2] < 1) | (P[:, 4] < 1); P[:, 1:] = np.maximum(P[:, 1:], 0); P[:, 0] %= PER
    w = win(l, list(P.T)); out = []
    for h in (w & ~bad).reshape(5, 19):
        a = b = 9
        while h[9] and a > 0 and h[a-1]: a -= 1
        while h[9] and b < 18 and h[b+1]: b += 1
        out.append(int(b-a+1) if h[9] else 0)
    return out
def var(l, nm):  # 강화판 → 원본(혜성 = 꼬리 끔, 반사판 = 원본) / '-' = 뺌
    l = copy.deepcopy(l); rm = nm.endswith('-'); nm = nm.rstrip('-')
    if nm == 'cs': (l.pop('cs') if rm else l['cs'].__setitem__('item', 'ability_off')); return l
    o, i = {'la': ('turret', LA), 'cr': ('turret', CR), 'gn': ('turret', GN), 'L': ('planets', PL), 'spr': ('planets', SP), 'gi': ('sun', 0), 'rf': ('refl', 0)}[nm]
    if rm:
        if nm == 'L': l['planets'][PL] = dict(l['planets'][PL], p=(-5000.0, -5000.0))  # 인덱스(gun target) 유지
        else: l[o].pop(i)
        return l
    if nm == 'rf': l['refl'][0]['boost'] = False
    elif nm == 'L': l['turret'][GN]['strong'] = False
    else: l[o][i].pop('strong', None)
    return l
VAR = ['la', 'cr', 'gn', 'spr', 'gi', 'cs', 'rf']; REM = ['la-', 'cr-', 'gn-', 'L-', 'spr-', 'gi-', 'rf-']
def clip(x): return max(0., min(1., x))
def wins(X, w): i, j = np.where(w); return np.stack([X[0][i]] + [x[j] for x in X[1:]], 1)
def score(l, S, cur=0.):
    X = samples(l, S); w, q = win(l, fl_(X), True); w = w.reshape(len(X[0]), -1); m = int(w.sum())
    if m < 12: return dict(s=m*1e-6, n=m)
    A = w.any(1); Lw = float(A.mean()); dens = float(m/A.sum()/w.shape[1]); s = min(1., (dens/.03)**.7)*clip(Lw/.15)*max(.05, 1 - 6*max(0, Lw - .22)); o = dict(n=m, Lw=round(Lw, 3), dens=round(dens, 4))
    if s < cur: return dict(o, s=0)
    r_ = np.random.default_rng(3); I = lambda a, b: r_.integers(a, b, 320); t = tk(l); Y = [np.arange(4, PER, 18), I(0, 200), I(2, t + 1), I(0, 300), I(2, t + 1)]; m_ = max(20, int(W2(l, Y).sum()))
    dr = [float(W2(l, z(Y, 2)).sum()/m_), float(W2r(l, z(Y, 4)).sum()/m_)] + [float(W2(var(l, 'spr-'), Y).sum()/m_)]; o['drop'] = [m_] + [round(x, 3) for x in dr]
    for x in dr: s *= 1/(1 + 15*x)
    if s < cur: return dict(o, s=0)
    il = idle(l); o['idle'] = il; s *= 1/(1 + il)
    if s < cur: return dict(o, s=0)
    us = q['used'].reshape(w.shape); w2 = w & (us <= .9)
    if w2.sum() < 8: s *= .4; w2 = w
    V = wins(X, w2); V = V[np.random.default_rng(1).permutation(len(V))]
    sc = V_([(np.abs(V - v) <= (8, 9, 6, 9, 6)).all(1).sum() for v in V[:300]]); B = sorted([(sum(min(x, 12) for x in b) + 4*min(min(b), 10), b, V[i].tolist()) for i in np.argsort(-sc)[:12] for b in [bands(l, V[i].tolist())]], reverse=True)[0]
    o['band'] = B[1]; o['sol'] = [int(x) for x in B[2]]; s *= clip((min(B[1])-1)/8)*.75 + .25*clip(B[0]/100); o['s'] = s
    if s < cur: return dict(o, s=0)
    ch = {}
    for nm in VAR + REM:
        w3 = W2(var(l, nm), X); lost = float((w & ~w3).sum()/m); new = float((w3 & ~w).sum()/m); ch[nm] = (round(lost, 2), round(new, 2))
        s *= (.25 + .75*clip(lost/.7)) if nm.endswith('-') else (.35 + .65*clip((lost + new)/.3))
        if s < cur: return dict(o, s=0)
    o['ch'] = ch; o['s'] = s; return o
def ok(l):
    P = pts(l); G = l.get('G'); rf = l['refl'][0]; a = rf['ang']; e = [V_(rf['p']) + k*rf['len']/2*V_([math.cos(a), math.sin(a)]) for k in (-1, 1)]; sp = l['sun'][0]['p']
    return all(inb(p, 25) for p in P) and all(dist(P[i], P[j]) > 80 for i in range(len(P)) for j in range(i)) and all(dist(p, l['ship']) > 90 for p in P) and all(inb(x, 20) for x in e) \
        and 130 < sp[0] < W - 130 and 130 < sp[1] < H - 130 and .25 <= l['fuel'] <= .6 and 450 <= l['vmax'] <= 520 and (G is None or (inb(G, 55) and all(dist(G, p) > 70 for p in P)))
def mut(l, r, sc):
    l = copy.deepcopy(l); N = r.normal
    for _ in range(r.integers(1, 4)):
        k = int(r.integers(0, 12))
        if k < 3:
            q = l['turret'][k]; q['phase'] = round((q['phase'] + N(0, .08*sc)) % 4, 4)
            if r.random() < .4: q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2))
            if q['kind'] == 'gun': P = l['planets'][PL]['p']; q['aim'] = round(math.degrees(math.atan2(P[1] - q['p'][1], P[0] - q['p'][0])), 2); q['reach'] = round(dist(q['p'], P) - 66, 1)
            elif r.random() < .4: q['aim'] = round(q['aim'] + N(0, 2*sc), 2); q['reach'] = round(float(q['reach'] + N(0, 6*sc)), 1)
        elif k == 3:
            q = l['planets'][PL]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2)); gn = l['turret'][GN]; P = q['p']; gn['aim'] = round(math.degrees(math.atan2(P[1] - gn['p'][1], P[0] - gn['p'][0])), 2); gn['reach'] = round(dist(gn['p'], P) - 66, 1)
        elif k == 4: q = l['planets'][SP]; q['p'] = rd(V_(q['p']) + N(0, 6*sc, 2)); q['fan'] = round(q['fan'] + N(0, 6*sc), 1)
        elif k == 5: q = l['sun'][0]; q['p'] = rd(V_(q['p']) + N(0, 8*sc, 2)); q['phase'] = round((q['phase'] + N(0, .1*sc)) % 4, 2)
        elif k == 6: c = l['cs']; c['ph'] = round((c['ph'] + N(0, .1*sc)) % 12, 2); c['x'] = round(c['x'] + N(0, 8*sc), 1)
        elif k == 7: q = l['refl'][0]; q['p'] = rd(V_(q['p']) + N(0, 6*sc, 2)); q['ang'] = round(q['ang'] + N(0, .05*sc), 3)
        elif k == 8: l['vmax'] = float(round(l['vmax'] + N(0, 8*sc))); l['fuel'] = round(float(l['fuel'] + N(0, .03*sc)), 2)
        elif k == 9: l['v0'] = rd(V_(l['v0']) + N(0, 4*sc, 2))
        else: l['G'] = rd(V_(l['G']) + N(0, 10*sc, 2))
    return l
KEYS = ('n', 'Lw', 'dens', 'drop', 'idle', 'band', 'sol', 'ch')
if __name__ == '__main__':
    md, seed, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); r = np.random.default_rng(seed); t0 = time.time(); ng = it = 0
    if md == 'gen':
        C = []
        while time.time() - t0 < secs:
            ng += 1; x = gen(r)
            if not x: continue
            l, S = x; it += 1
            if not goal(l, S): continue
            o = score(l, S); C.append((dict(o, ens=l.pop('_info')), l, o.get('sol', S))); print(len(C), round(o['s'], 5), {k_: o.get(k_) for k_ in KEYS if k_ != 'ch'}, round(time.time()-t0), flush=True)
        C.sort(key=lambda o: -o[0]['s']); pool = C[:6]; print('gen', ng, 'built', it, 'scored', len(C), FAIL, round(time.time()-t0))
    else:
        pool = sorted([(score(l, S), l, S) for f in sys.argv[4:] for o, l, S in json.load(open(f))[:int(os.environ.get('TOPK', 4))]], key=lambda o: -o[0]['s']); print([round(o[0]['s'], 5) for o in pool], round(time.time()-t0), flush=True)
        while time.time() - t0 < secs:
            i = int(r.integers(len(pool))); o, l, S = pool[i]; l2 = mut(l, r, r.choice([.3, 1, 2])); it += 1
            if not ok(l2): continue
            o2 = score(l2, S, o['s'])
            if o2['s'] > o['s']: pool[i] = (o2, l2, o2.get('sol', S)); print(it, round(o2['s'], 5), {k_: o2.get(k_) for k_ in KEYS}, round(time.time()-t0), flush=True)
        pool.sort(key=lambda o: -o[0]['s']); print('it', it)
    json.dump(pool, open(f't156e_{"p" if md == "gen" else "o"}_{seed}.json', 'w'))
    for o in pool[:2]: print({k_: o[0].get(k_) for k_ in KEYS}, o[2])
