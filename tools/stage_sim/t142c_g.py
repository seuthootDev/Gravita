# T142c Stage 113 생성기 (t142b_g 격자 틀): 레이저 박자 출발 → 밀기 1(성운 들기 전 시작, 성운 속에서 뗌) →
#  행성 M을 도는 플라즈마 폭풍 곁 → 태양풍 띠(손 뗌) → 밀기 2 → 밀리초 펄서 → Goal.
#  밀기 1 [L+A1, L+A1+N1), 밀기 2 [B1+G, B1+G+N2). 박자 하나 PER = 레이저 주기 = 폭풍 한 바퀴 = 펄서 주기의 배수 → 출발 L 격자 0..PER-1.
# python t142c_g.py <seed> <secs> → t142c_g_<seed>.json  (sim36, NUMBA_NUM_THREADS=12)
import sys, os, json, time, copy, math, numpy as np, sim36
from scipy.ndimage import distance_transform_edt
W_, H_ = 1440, 756
def U(r, a, b): return float(r.uniform(a, b))
def inside(p, m=50): return m < p[0] < W_ - m and m < p[1] < H_ - m
def tk(l): return int(l['fuel']*60)
def PER(l): return int(l['per'])
KEYS = (('res', np.int8, 'res'), ('used', np.float32, 'used'), ('fr', np.int16, 'fr'), ('got', bool, 'got'), ('cf', np.int16, 'cloud_f'))
def axes(l, st):
    sL, sA, sN, sG, sM = st
    return (np.arange(0, PER(l), sL), np.arange(0, int(l.get('amax', os.environ.get('AMAX', 150))), sA), np.arange(0, tk(l) + 3, sN),
            np.arange(0, int(os.environ.get('GMAX', 360)), sG), np.arange(0, tk(l) + 3, sM))
def lattice(l, st=(6, 6, 3, 12, 3), **kw):
    ax = axes(l, st); LS = ax[0]
    g = np.meshgrid(*ax[1:], indexing='ij'); a1, n1, gg, n2 = (x.ravel() for x in g); sh = tuple(len(x) for x in ax)
    out = {k: np.zeros(sh, t) for k, t, _ in KEYS}
    for i, L in enumerate(LS):
        A = L + a1; B = A + n1; A2 = B + gg; B2 = A2 + n2
        q = sim36.run(l, A, B, A2=A2, B2=B2, L=int(L), maxf=int(L) + int(os.environ.get('MAXF', 1500)), **kw)
        for k, t, s in KEYS: out[k][i] = np.asarray(q[s]).reshape(sh[1:])
    return ax, out
def depth(M, st):
    if not M.any(): return 0.0
    M = np.pad(M, ((0, 0),)*4 + ((0, 1),))
    return float(distance_transform_edt(M, sampling=st).max())
def need2(W): return W & ~W[:, :, :, :, :1] & ~W[:, :, :1]  # 밀기 둘 다 필요
def variant(l, what):
    q = copy.deepcopy(l)
    if what == 'laser_off': [t.update(item='ability_off') for t in q['turret']]  # 둘 다(아이템 둘) — 'laser_off1'은 하나만  # 지름길(스펙): 레이저 능력 무효
    elif what == 'laser_off1': q['turret'][0]['item'] = 'ability_off'
    elif what == 'laser_off2': q['turret'][1]['item'] = 'ability_off'
    elif what == 'laser_off3': q['turret'][2]['item'] = 'ability_off'
    elif what == 'ms_plain': [p.update(item='ability_off') for p in q['pulsar']]  # 원본 펄서 박자
    elif what == 'ms_off': q['pulsar'] = []
    elif what == 'wind_plain': [w.update(item='ability_off') for w in q['wind']]  # 원본 바람 세기
    elif what == 'no_wind': q['wind'] = []
    elif what == 'no_storm': q['storm'] = []
    elif what == 'no_M': q['planets'] = []
    return q
def idle_any(l, step=1):
    Ls = np.arange(0, PER(l), step)
    return any(sim36.run(l, [L], [L], L=int(L), maxf=int(L) + 1800)['res'][0] == 1 for L in Ls)
def neb_xy(c, f):
    tv = c.get('travel', (0.0, 0.0)); Lt = math.hypot(*tv)
    if Lt < 1e-6: return np.array(c['p'], float)
    s_ = ((f/60.0 + c.get('phase', 0.0))*sim36.NEBULA_SPEED) % (2*Lt); k = (s_ if s_ <= Lt else 2*Lt - s_)/Lt
    return np.array([c['p'][0] + tv[0]*k, c['p'][1] + tv[1]*k])
def hidden_release(l, P, n=300, seed=0):
    """좋은 칸 P(L,A1,N1,G,N2) 표본에서 밀기 1을 성운 밖에서 시작해 성운 안에서 뗀 비율."""
    if len(P) == 0: return 0.0
    P = np.asarray(P)[np.random.default_rng(seed).permutation(len(P))[:n]]; c = l['clouds'][0]; R = c['r']*sim36.NEBULA_SCALE; ok = 0
    for L in np.unique(P[:, 0]):
        m = P[P[:, 0] == L]; A = L + m[:, 1]; B = A + m[:, 2]
        q = sim36.run(l, A, B, A2=B + m[:, 3], B2=B + m[:, 3] + m[:, 4], L=int(L), maxf=int(B.max()) + 2, trace=True)
        tr = q['tr']
        for e in range(len(m)):
            def at(f):
                i = min(int(f) - int(L), len(tr) - 1); return np.array([tr[i][0][e], tr[i][1][e]])
            inA = np.hypot(*(at(A[e]) - neb_xy(c, A[e]))) < R; inB = np.hypot(*(at(B[e]) - neb_xy(c, B[e]))) < R
            ok += (not inA) and inB
    return ok/len(P)
def evals(l, st=None, full=True):
    st = st or tuple(int(x) for x in os.environ.get('ST', '8,8,4,15,4').split(','))
    if idle_any(l, 3): return None
    ax, o = lattice(l, st); W = o['res'] == 1
    if W.sum() < 30: return None
    good = need2(W)
    s = dict(W=int(W.sum()), G=int(good.sum()))
    if s['G'] == 0: return None
    s['Lw'] = round(float(good.any(axis=(1, 2, 3, 4)).mean()), 3)
    s['hold'] = round(float((good & (o['used'] > 0.97)).sum()/good.sum()), 3)
    s['d'] = round(depth(good, st), 1)
    s['score'] = 0.0
    if not full or s['d'] < float(os.environ.get('DMIN', 5)): return s
    idx = np.argwhere(good); P = np.array([[ax[k][i[k]] for k in range(5)] for i in idx])
    def keep(v):  # 변형 배치에서도 이기는 좋은 칸 비율
        Wv = lattice(variant(l, v), st)[1]['res'] == 1; return round(float((Wv & good).sum()/good.sum()), 3)
    s['msp'] = keep('ms_plain'); s['wpl'] = keep('wind_plain'); s['nw'] = keep('no_wind')
    Wn = lattice(variant(l, 'no_storm'), st)[1]['res'] == 1; s['stk'] = round(1 - float(W.sum())/max(1, Wn.sum()), 3)  # 폭풍이 죽인 승리 몫
    q = variant(l, 'laser_off')
    if idle_any(q, 3): s['lo'] = 0.0
    else:
        Wl = lattice(q, st)[1]['res'] == 1; s['lo'] = round(float(need2(Wl).any(axis=(1, 2, 3, 4)).mean()), 3)  # 레이저 끔 창
    s['score'] = s['d']**2/36 * np.log1p(s['G']) * min(1.0, s['Lw']/0.15) * max(0.05, 1 - 5*max(0, s['Lw'] - 0.38)) \
        * max(0.1, min(1.0, (s['lo'] - s['Lw'])/0.1)) * (1.1 - s['msp']) * (1.1 - min(s['wpl'], s['nw'])) \
        * (0.2 + min(0.5, s['stk'])) * (1 - 0.8*s['hold'])
    return s
def perp_pt(xy, k, off):
    d = xy[min(k + 1, len(xy) - 1)] - xy[max(k - 1, 0)]; d = d/max(np.hypot(*d), 1e-9); return xy[k] + np.array([-d[1], d[0]])*off, d
def objs(l):
    o = [np.array(p['p']) for p in l['planets']] + [np.array(p['p']) for p in l['pulsar']] + [np.array(t['p']) for t in l['turret']]
    o += [np.array(w['p']) for w in l['wind']]
    return o
def far(l, p, dmin): return all(np.hypot(*(p - o_)) >= dmin for o_ in objs(l))
FAIL = {}
def F(k): FAIL[k] = FAIL.get(k, 0) + 1
def side(r): return 1 if r.random() < .5 else -1
def tr(l, L, A, N, G=0, N2=0, maxf=1500):
    B = L + A + N
    q = sim36.run(l, [L + A], [B], A2=[B + G], B2=[B + G + N2], L=L, maxf=L + maxf, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
def alive(q, xy, n): return q['res'][0] in (0, 1) or len(xy) > n
def gen(r):
    per = 240; v = U(r, 150, 230); y0 = U(r, 200, H_ - 200); va = np.radians(U(r, -15, 15))
    l = dict(ship=(90.0, round(y0, 1)), v0=(round(v*np.cos(va), 2), round(v*np.sin(va), 2)), wb=(0, 0, W_, H_), fuel=round(U(r, 0.5, 0.9), 2),
             margin=160.0, vmax=float(int(U(r, 480, 620)/20)*20), per=per, planets=[], pulsar=[], turret=[], wind=[], storm=[], clouds=[])
    # [1] 레이저: 출발 직선 길(x 200~380)을 가로지르는 빔
    q, xy = tr(l, 0, 0, 0, maxf=200)
    ks = [k for k in range(len(xy)) if 160 < xy[k][0] < 340]
    if not ks: F(0); return None
    for nl in range(2):  # 레이저 둘: 하나는 길 앞에서 비스듬히(길게 덮음), 하나는 옆에서 가로지름
        k = ks[r.integers(len(ks))]; _, d = perp_pt(xy, k, 0)
        d0 = U(r, 120, 240); be = np.radians(side(r)*U(r, 40, 140))
        u = np.array([d[0]*np.cos(be) - d[1]*np.sin(be), d[0]*np.sin(be) + d[1]*np.cos(be)]); tp = xy[k] + u*d0
        if not inside(tp, 30) or float(np.hypot(*(xy - tp).T).min()) < 45 or not far(l, tp, 90): F(0); return None
        ang = math.degrees(math.atan2(*(xy[k] - tp)[::-1]))
        l['turret'].append(dict(kind='laser', p=(round(float(tp[0]), 1), round(float(tp[1]), 1)), aim=round(ang, 2), reach=round(d0 + U(r, 40, 130), 1),
                                period=per//2, phase=round(U(r, 0, per/120), 2)))
        sp = np.array(l['ship']) - tp; al = sp @ (-u)
        if 0 < al < l['turret'][-1]['reach'] + 20 and abs(sp @ np.array([-u[1], u[0]])) < 40: F(0); return None  # 빔이 출발 자리를 덮지 않음
    # 레이저에 안 맞는 L 하나
    for L0 in r.permutation(per)[:40]:
        if sim36.run(l, [0], [0], L=int(L0), maxf=int(L0) + 200)['res'][0] != 15: break
    else: F(1); return None
    L0 = int(L0)
    A1 = int(r.integers(10, 110)); N1 = int(U(r, 0.35, 0.7)*tk(l))
    q, xy = tr(l, L0, A1, N1, maxf=700)
    if not alive(q, xy, A1 + N1 + 100): F(1); return None
    kB = A1 + N1  # 손 뗀 자리(트레이스 첫 줄 = L0)
    # [2] 행성 M + 도는 폭풍: 손 뗀 뒤 길 옆
    ks = [k for k in range(kB + 15, min(len(xy), kB + 160)) if 450 < xy[k][0] < 1000 and inside(xy[k], 90)]
    if not ks: F(2); return None
    for _ in range(10):
        k = ks[r.integers(len(ks))]; Ro = U(r, 130, 180); pM, _ = perp_pt(xy, k, side(r)*U(r, 95, Ro - 10))
        if not inside(pM, 150) or not far(l, pM, 260): continue
        w = side(r)*2*np.pi*60/per
        l['planets'] = [dict(p=(round(float(pM[0]), 1), round(float(pM[1]), 1)), cls=1)]; l['storm'] = []
        q2, x2 = tr(l, L0, A1, N1, maxf=900)
        if not alive(q2, x2, k + 150): FAIL['3a'] = FAIL.get('3a', 0) + 1; continue
        okp = []
        for ph in np.arange(0, 2*np.pi, np.pi/8) + U(r, 0, np.pi/8):
            l['storm'] = [dict(orbit=(l['planets'][0]['p'][0], l['planets'][0]['p'][1], round(Ro, 1), round(w, 6), round(float(ph), 4)), r=40.0)]
            q2, x2 = tr(l, L0, A1, N1, maxf=900)
            if alive(q2, x2, k + 150):
                sx = np.array([sim36.storm_xy(l['storm'][0], L0 + j) for j in range(len(x2))])
                okp.append(float(ph))
        if len(okp) > 15: okp = okp[::2]  # 폭풍이 길을 거의 안 막음

        if okp: break
    else: F(3); return None
    l['storm'][0]['orbit'] = l['storm'][0]['orbit'][:4] + (round(okp[r.integers(len(okp))], 4),)
    q, xy = tr(l, L0, A1, N1, maxf=1000)
    sto = np.array(l['storm'][0]['orbit'][:2])
    # [3] 태양풍 띠: M 영향권을 벗어난 뒤 길 위, 길을 비스듬히 밀어냄
    kM = int(np.argmin(np.hypot(*(xy - sto).T)))
    ks = [k for k in range(kM + 20, min(len(xy) - 5, kM + 220)) if inside(xy[k], 90) and np.hypot(*(xy[k] - sto)) > 260 and far(l, xy[k], 150)]
    if not ks: F(5); return None
    base = copy.deepcopy(l)
    for _ in range(8):
        l = copy.deepcopy(base); k = ks[r.integers(len(ks))]; _, d = perp_pt(xy, k, 0)
        a = math.degrees(math.atan2(d[1], d[0])) + side(r)*U(r, 60, 120)
        l['wind'] = [dict(p=(round(float(xy[k][0]), 1), round(float(xy[k][1]), 1)), size=(round(U(r, 170, 260), 1), round(U(r, 70, 100), 1)), ang=round(a, 2), strong=True)]
        q2, x2 = tr(l, L0, A1, N1, maxf=1200)
        if alive(q2, x2, k + 80) and q2['wind_f'][0] > 8: q, xy = q2, x2; break
    else: F(6); return None
    kw = [j for j in range(len(xy)) if np.hypot(*(xy[j] - np.array(l['wind'][0]['p']))) < 60]
    kW = kw[-1] if kw else k
    # [3] 밀기 2 + 밀리초 펄서 + Goal
    base = copy.deepcopy(l)
    for _ in range(12):
        l = copy.deepcopy(base)
        G = kW - kB + int(U(r, 5, 40)); N2 = max(4, int(U(r, 0.5, 1.0)*(tk(l) - N1)))
        q, xy = tr(l, L0, A1, N1, G, N2, maxf=1500); n = len(xy) - 2
        k2 = kB + G
        if not alive(q, xy, k2 + 100): F(7); continue
        ks = [m for m in range(k2 + N2//2, min(n, k2 + 200)) if inside(xy[m], 80)]
        if not ks: F(7); continue
        m = ks[r.integers(len(ks))]; pp, _ = perp_pt(xy, m, side(r)*U(r, 80, 160))
        if not inside(pp, 60) or not far(l, pp, 170): F(8); continue
        on = float(r.choice([1.0, 1.5, 2.0] if per == 240 else [1.0, 1.5])); on = on if (per % int(round(on*60))) == 0 else 1.0
        l['pulsar'] = [dict(p=(round(float(pp[0]), 1), round(float(pp[1]), 1)), on=on, off=on, phase=round(U(r, 0, 2*on), 2), strong=True)]
        q, xy = tr(l, L0, A1, N1, G, N2, maxf=1500); n = len(xy) - 2
        qb, xb = tr(l, L0, A1, N1, G, 0, maxf=1500)
        npu = int(np.argmin(np.hypot(*(xy - pp).T)))
        kg = [g for g in range(npu + 10, min(n, npu + 250)) if inside(xy[g], 60) and far(l, xy[g], 100)
              and float(np.hypot(*(xb - xy[g]).T).min()) > 80 and float(np.hypot(*(xy[:k2] - xy[g]).T).min()) > 200]
        if not kg: F(9); continue
        Gp = xy[kg[r.integers(len(kg))]]; l['G'] = (round(float(Gp[0]), 1), round(float(Gp[1]), 1)); break
    else: return None
    ax, o = lattice(l, (18, 15, 6, 30, 6)); W = o['res'] == 1
    if not need2(W).any(): F(10); return None
    return l

def segdist(p, a, b):
    ab = b - a; t = np.clip(((p - a) @ ab)/max(ab @ ab, 1e-9), 0, 1); return float(np.hypot(*(p - a - ab*t)))
def hazards(l):
    """(점, 반경) 몸체 + (선분) 빔 — 성운 아래 금지(RULES 가스 구름)."""
    pts = [(np.array(p['p']), 50*0.85 + 5) for p in l['planets']] + [(np.array(t['p']), 18*0.85 + 5) for t in l['turret']]
    pts += [(np.array(p['p']), 25.0) for p in l['pulsar']]
    segs = []
    for t in l['turret']:
        a = math.radians(t['aim']); p = np.array(t['p']); segs.append((p, p + np.array([math.cos(a), math.sin(a)])*t['reach']))
    return pts, segs
def neb_ok(l, c, fA, fB, SA, SB, fs=None):
    R = c['r']*sim36.NEBULA_SCALE; pts, segs = hazards(l)
    if np.hypot(*(SB - neb_xy(c, fB))) > R - 12 or np.hypot(*(SA - neb_xy(c, fA))) < R + 8: return False
    tv = np.array(c['travel']); P0 = np.array(c['p'])
    for t_ in np.linspace(0, 1, 9):
        X = P0 + tv*t_
        if not inside(X, R*float(os.environ.get('NEBIN', 0))): return False
        if any(np.hypot(*(X - p)) < R + rr + 10 for p, rr in pts): return False
        if any(segdist(X, a, b) < R + 18 for a, b in segs): return False
        for so in l['storm']:
            if abs(np.hypot(*(X - np.array(so['orbit'][:2]))) - so['orbit'][2]) < R + 34 + 15: return False
        if np.hypot(*(X - np.array(l['ship']))) < R + 50 or np.hypot(*(X - np.array(l['G']))) < R + 40: return False
        for w in l['wind']:
            if np.hypot(*(X - np.array(w['p']))) < R + max(w['size'])/2: return False
    return True
def place_nebula(l, c, r=None, tries=4000):
    """해법 칸 c(L,A1,N1,G,N2)의 밀기 1 시작은 성운 밖, 뗀 자리는 성운 안. 반경 큰 것 우선."""
    r = r or np.random.default_rng(0); L, A1, N1 = map(int, c[:3]); fA, fB = L + A1, L + A1 + N1
    q, xy = tr(l, L, A1, N1, int(c[3]), int(c[4]), maxf=A1 + N1 + 5); SA, SB = xy[A1], xy[A1 + N1]
    best = None
    for _ in range(tries):
        rr = U(r, 55, 110); R = rr*sim36.NEBULA_SCALE; tvl = U(r, 40, 140); th = U(r, 0, 2*np.pi); tv = np.array([math.cos(th), math.sin(th)])*tvl
        ph = U(r, 0, 2*tvl/sim36.NEBULA_SPEED); c0 = dict(p=(0.0, 0.0), r=round(rr, 1), strong=True, travel=(round(float(tv[0]), 1), round(float(tv[1]), 1)), phase=round(ph, 2))
        ctr = SB + np.array([math.cos(U(r, 0, 2*np.pi)), math.sin(U(r, 0, 2*np.pi))])*U(r, 0, R - 15)
        p0 = ctr - (neb_xy(c0, fB) - np.zeros(2)); c0['p'] = (round(float(p0[0]), 1), round(float(p0[1]), 1))
        if neb_ok(l, c0, fA, fB, SA, SB) and (best is None or rr > best['r']): best = c0
    return best
D8 = np.arange(-8, 9)
def runs(l, P):
    P = np.asarray(P); L = P[:, 0]; A = L + P[:, 1]; B = A + P[:, 2]; A2 = B + P[:, 3]; B2 = A2 + P[:, 4]
    out = np.zeros(len(P), np.int8); fu = np.zeros(len(P)); gt = np.zeros(len(P), bool)
    for Lv in np.unique(L):
        m = L == Lv; q = sim36.run(l, A[m], B[m], A2=A2[m], B2=B2[m], L=int(Lv), maxf=int(Lv) + 1800)
        out[m] = q['res']; fu[m] = q['fuel']; gt[m] = q['got']
    return out, fu, gt
def band(l, c, star=False, stop=3):
    w = []
    for k in range(5):
        P = np.repeat(c[None], len(D8), 0); P[:, k] += D8; ok = (P >= 0).all(1)
        if k == 0: P[:, 0] %= PER(l)
        r_, fu, gt = runs(l, P); win = (r_ == 1) & ok & (gt if star else True)
        if k in (2, 4):
            for j in range(9, len(D8)):
                if fu[j - 1] <= 1e-9: win[j:] = False; break
        if not win[8]: return w + [0]*(5 - k)
        a = b = 8
        while a > 0 and win[a - 1]: a -= 1
        while b < len(D8) - 1 and win[b + 1]: b += 1
        w.append(b - a + 1)
        if w[-1] < stop: return w + [0]*(4 - k)
    return w
def push2_in_belt(l, c):
    L, A1, N1, G, N2 = map(int, c); q, xy = tr(l, L, A1, N1, G, N2, maxf=A1 + N1 + G + N2 + 2); k0 = A1 + N1 + G
    for w in l['wind']:
        a = math.radians(w['ang']); d = xy[k0:k0 + N2] - np.array(w['p'])
        u = d @ np.array([math.cos(a), math.sin(a)]); v = d @ np.array([-math.sin(a), math.cos(a)])
        if ((abs(u) < w['size'][0]/2) & (abs(v) < w['size'][1]/2)).any(): return True
    return False
def robust_best(l, K=40, st=(8, 6, 2, 12, 2), star=False):
    from scipy.ndimage import uniform_filter
    ax, o = lattice(l, st); W = o['res'] == 1; good = need2(W) & (o['got'] if star else True)
    good[:, ax[1] < int(os.environ.get('AMIN', 20))] = False
    if not good.any(): return None
    idx = np.argwhere(good); dens = uniform_filter(good.astype(float), size=3); best = None
    for i in np.argsort(-dens[tuple(idx.T)])[:K]:
        c = np.array([ax[k][idx[i][k]] for k in range(5)])
        if push2_in_belt(l, c) or c[1] < int(os.environ.get('AMIN', 20)): continue
        w = band(l, c, star)
        if best is None or (min(w), sum(w)) > (min(best[2]), sum(best[2])): best = (min(w), c, w)
    if best is None: return None
    return dict(rb=int(best[0]), cell=[int(x) for x in best[1]], bands=best[2])

if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = evals(l)
        if not s: print('none', flush=True); continue
        st['ev'] += 1; print(round(time.time() - t0), s, flush=True)
        if s['score'] > 0:
            rb = robust_best(l, int(os.environ.get('RK', 40)))
            s.update(rb or dict(rb=0)); s['score2'] = s['score']*min(1.0, s['rb']/6)**2
            nb = place_nebula(l, np.array(rb['cell'])) if rb else None
            if nb: l['clouds'] = [nb]; s['nebr'] = nb['r']
            else: s['score2'] *= 0.05
            print('  rob', rb, 'neb', nb, s['score2'], flush=True)
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score2']); json.dump(best[:15], open(f't142c_g_{seed}.json', 'w'), default=float)
    print(FAIL); print(st, 'sec', round(time.time() - t0))
