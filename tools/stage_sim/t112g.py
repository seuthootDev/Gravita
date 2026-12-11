# T112 Stage 62 배치 생성(sim28): 출발(행성 M 영향권 안에서 휘며) → 밀기(A, N) 구간 곁 TGF 행성 S(섬광 고리 안) →
#  봉인탄 길이 밀기 앞뒤 길을 가로지름 → Goal 칸. 포대 주기 = TGF 주기 240.
#  표 = L(0~239, STEPL) × A × N. L마다 run을 나눠 TGF shift와 포대 위상(at_L)을 같이 옮긴다(sim28 shift는 포대를 안 옮김).
#  칸 조건: 방치·꾹·톡 WIN 0 · WIN A 띠 하나 · 출발 창(원형) 60~WLMAX · 포대 무효·TGF 무효 각각 창 + GAIN 이상 또는 WIN ×RAT 이상 ·
#  WIN은 행성 몸체 + CLEAR 밖 · 중력 끔 ≤ 25% · 연료 2/3 이상 WIN 있음.
#  사용: python t112g.py <seed> <초>  → 줄마다 [점수, 창, 칸 x, y, WIN, 포대무효창, TGF무효창, a0, a1, 포대무효비, TGF무효비] + 배치 json.
import os, sys, json, time, numpy as np
import sim28 as S
from t111g import with_item, circ, bands, seg_clear
C = 24; NX, NY = 48, 27; R = 44.0; k = int(np.ceil(R/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
PER = 240
STEPL = int(os.environ.get('STEPL', 10)); Ls = np.arange(0, PER, STEPL)
AST = int(os.environ.get('AST', 4)); AMAX = int(os.environ.get('AMAX', 148)); As = np.arange(0, AMAX + 1, AST)
AMIN = int(os.environ.get('AMIN', 12)); CLEAR = float(os.environ.get('CLEAR', 20))
AW = int(os.environ.get('AW', 10)); AWMAX = int(os.environ.get('AWMAX', 70)); WLMAX = int(os.environ.get('WLMAX', 200))
GAIN = int(os.environ.get('GAIN', 30)); RAT = float(os.environ.get('RAT', 1.3)); MAXF = int(os.environ.get('MAXF', 900)); NST = int(os.environ.get('NST', 3)); HOLD = float(os.environ.get('HOLD', 1.0))
TGF_I = 1  # lay['planets'][1] = TGF


def at_L(lay, L):
    # sim28 shift는 마그네타 SGR·지자기 폭풍만 옮긴다 → 포대와 제트(TGF) 위상은 phase에 L을 더해 옮긴다.
    sh = lambda ph, per: ((round(ph*60) + L) % per)/60.0
    return dict(lay, turret=[dict(t, phase=sh(t['phase'], t.get('period', 240))) for t in lay.get('turret', [])],
                planets=[dict(p, phase=sh(p.get('phase', 0.0), S.JET_PERIOD)) if p.get('ab') in ('blue', 'giant', 'tgf') else p
                         for p in lay['planets']])


def grid(nf):
    Ns = np.unique(np.r_[0, 2, np.arange(0, nf + 1, NST), nf])
    AA, NN = np.meshgrid(As, Ns, indexing='ij')
    return Ns, AA.ravel(), NN.ravel()


def cover(lay, AA, NN, clear=False, **kw):
    out = []
    for L in Ls:
        o = S.run(at_L(lay, L), AA, AA + NN, L=0, maxf=MAXF, trace=True, shift=int(L), **kw)
        V = np.zeros((len(AA), NY, NX), bool); dead = o['fr']
        for f, (x, y, *_) in enumerate(o['tr']):
            alive = (dead == 0) | (f < dead - 1)
            ins = alive & (x >= 0) & (x < NX*C) & (y >= 0) & (y < NY*C); idx = np.where(ins)[0]
            V[idx, (y[idx]//C).astype(int), (x[idx]//C).astype(int)] = True
        D = np.zeros_like(V)
        for dy, dx in DISK: D |= np.roll(np.roll(V, dy, 1), dx, 2)
        D = D.reshape(len(AA), -1)
        if clear and len(o['tr']):
            ok = np.ones(len(AA), bool)
            X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
            al = np.arange(len(X))[:, None] < np.where(dead > 0, dead - 1, 10**6)[None, :]
            for p in lay['planets']:
                dm = np.where(al, np.hypot(X - p['p'][0], Y - p['p'][1]), 1e9).min(0); ok &= dm >= S.PLANET[p['cls']][0] + CLEAR
            D &= ok[:, None]
        out.append(D)
    return np.array(out)  # (L, AN, cells)


GR = 26 + S.REACH


def hits(lay, Ls_, AA, NN, goals, **kw):
    H = np.zeros((len(goals), len(Ls_), len(AA)), bool)
    for i, L in enumerate(Ls_):
        o = S.run(at_L(dict(lay, G=None, star=None), int(L)), AA, AA + NN, L=0, maxf=MAXF, trace=True, shift=int(L), **kw)
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); dead = o['fr']
        al = np.arange(len(X))[:, None] < np.where(dead > 0, dead - 1, 10**6)[None, :]
        for g, (gx, gy) in enumerate(goals):
            H[g, i] = (al & (np.hypot(X - gx, Y - gy) < GR)).any(0)
    return H


def score(lay):
    nf = int(round(lay['fuel']*60)); Ns, AA, NN = grid(nf); sh = (len(Ls), len(As), len(Ns))
    M = cover(lay, AA, NN, clear=True).reshape(*sh, -1)
    M0 = cover(lay, AA, NN).reshape(*sh, -1)
    bad0 = M0[:, :, 0].any((0, 1)) | M0[:, 0, -1].any(0) | M0[:, :, 1].any((0, 1))
    cand = M.any((0, 1, 2)) & ~bad0
    nm_ = M.reshape(len(Ls)*len(AA), -1).sum(0); n0_ = M0.reshape(len(Ls)*len(AA), -1).sum(0); cand &= n0_ <= 1.3*nm_
    if not cand.any(): return []
    win = M.any((1, 2))
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= (wl >= 60) & (wl <= WLMAX)
    if not cand.any(): return []
    res = {}
    for nm, l2 in (('t', with_item(lay, 'turret', 0, 'ability_off')), ('g', with_item(lay, 'planets', TGF_I, 'ability_off'))):
        Mx = cover(l2, AA, NN).reshape(*sh, -1)
        wx = np.array([circ(Mx[:, :, :, c].any((1, 2))) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
        nx = Mx.reshape(len(Ls)*len(AA), -1).sum(0)
        cand &= (wx >= wl + GAIN) | (nx >= RAT*np.maximum(nm_, 1))
        res[nm] = (wx, nx)
        if not cand.any(): return []
    Mg = cover(lay, AA, NN, grav=False).reshape(len(Ls)*len(AA), -1).sum(0)
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + C//2, (c//NX)*C + C//2
        if not (70 < x < 1080 and 70 < y < 580) or (x < 380 and y < 140): continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
        t = lay['turret'][0]
        if np.hypot(x - t['p'][0], y - t['p'][1]) < 70: continue
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 180: continue
        if Mg[c] > 0.25*nm_[c]: continue
        W = M[..., c]
        if not W[:, :, Ns >= 2*nf/3].any(): continue
        b = bands(As[W.any((0, 2))], AST)
        if len(b) != 1 or b[0][0] < AMIN: continue
        a0, a1 = b[0]
        if a1 - a0 < AW or a1 - a0 > AWMAX: continue
        wt, nt = res['t']; wg, ng = res['g']; base = max(nm_[c], 1)
        sc = min(a1 - a0, 40)*2 + min(wl[c], 150)/3 + min(wt[c] - wl[c], 100)/2 + min(wg[c] - wl[c], 100)/2 \
            + min(nt[c]/base - 1, 1.5)*20 + min(ng[c]/base - 1, 1.5)*20
        out.append((round(float(sc)), int(wl[c]), x, y, int(nm_[c]), int(wt[c]), int(wg[c]), a0, a1,
                    round(float(nt[c]/base), 2), round(float(ng[c]/base), 2)))
    out.sort(key=lambda r: -r[0]); out = out[:4]
    # 정확한 Goal 판정(26+REACH)으로 다시 잼: 창 60~WLMAX, 포대·TGF 무효 각각 창 + GAIN, A 띠 하나, 방치·꾹·톡 0
    if not out: return []
    goals = [(r[2], r[3]) for r in out]
    H = hits(lay, Ls, AA, NN, goals).reshape(len(goals), *sh)
    Ht = hits(with_item(lay, 'turret', 0, 'ability_off'), Ls, AA, NN, goals).reshape(H.shape)
    Hg = hits(with_item(lay, 'planets', TGF_I, 'ability_off'), Ls, AA, NN, goals).reshape(H.shape)
    ex = []
    for g, r in enumerate(out):
        W = H[g]
        if not W.any() or W[:, :, 0].any() or W[:, 0, -1].any() or W[:, :, 1].any(): continue
        wl = circ(W.any((1, 2)))*STEPL; wt = circ(Ht[g].any((1, 2)))*STEPL; wg = circ(Hg[g].any((1, 2)))*STEPL
        b = bands(As[W.any((0, 2))], AST)
        if not (60 <= wl <= WLMAX) or wt < wl + GAIN or wg < wl + GAIN or len(b) != 1: continue
        nmin = int(min(Ns[W[:, i].any(0)].min() for i in range(len(As)) if W[:, i].any()))
        hr = W[:, :, -1].sum()/max(W.any(2).sum(), 1)  # 그 (L, A)에서 끝까지 꾹도 WIN인 비율 — 작을수록 길이 판단이 산다
        if hr > HOLD: continue
        ex.append(('EXACT', wl, wt, wg, int(W.sum()), b[0], nmin, round(float(hr), 2), r[2], r[3]))
    return ex


def gen(rng):
    cp = 1; bp, Rp, st = S.PLANET[cp][:3]
    pp = rng.uniform([300, 180], [850, 470])
    r0 = rng.uniform(bp + 50, Rp*0.95); th = rng.uniform(0, 2*np.pi)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590) or (sx < 380 and sy < 140): return None
    vc = np.sqrt(st/r0); spd = vc*rng.uniform(0.7, 1.2); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.5, 0.3)
    t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
    v = (t*np.cos(tilt) + rad*np.sin(tilt))*spd
    fuel = float(rng.choice([0.75, 1.0, 1.25])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])])], G=None, star=None)
    a = int(rng.integers(AMIN, 80)); n = nf
    o = S.run(lay, [a], [a + n], L=0, maxf=MAXF, trace=True)
    P = np.array([(t_[0][0], t_[1][0]) for t_ in o['tr']])
    end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
    # TGF S: 밀기 구간 가운데 곁(고리 안)
    i = a + n//2
    if i + 2 >= min(end, len(P)): return None
    q = P[i]; tv = P[i + 1] - P[i - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    bt = S.PLANET[0][0]; off = rng.choice([-1, 1])*float(rng.uniform(bt + 35, bt + S.TGF_MARGIN - 5))
    tg = q + nv*off
    if not (90 < tg[0] < 1060 and 90 < tg[1] < 560) or np.hypot(*(tg - pp)) < bp + bt + 60: return None
    lay['planets'].append(dict(cls=0, p=[round(tg[0]), round(tg[1])], ab='tgf', phase=round(float(rng.integers(0, PER))/60, 4)))
    # 탄 길: TGF가 든 기준 길(같은 a, n) 위 한 점(밀기 앞 ~ 밀기 뒤)을 가로지름
    o = S.run(lay, [a], [a + n], L=0, maxf=MAXF, trace=True)
    P = np.array([(t_[0][0], t_[1][0]) for t_ in o['tr']])
    end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
    j0 = int(rng.integers(max(a - 50, 2), a + n + 40))
    if j0 + 2 >= min(end, len(P)): return None
    q = P[j0]; tv = P[j0 + 1] - P[j0 - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (80 < q[0] < 1070 and 80 < q[1] < 570): return None
    # 교차각: 마주 오기(0) ~ 직각(pi/2)
    dev = rng.choice([-1, 1])*float(rng.uniform(0, np.pi/2))
    ang = np.arctan2(-tv[1], -tv[0]) + dev
    bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(110, 300)); tp = q - bd*d0
    if not (40 < tp[0] < 1110 and 40 < tp[1] < 608): return None
    reach = d0 + float(rng.uniform(60, 260)); e = tp + bd*reach
    if not seg_clear(tp, e, lay['planets']): return None
    if any(np.hypot(*(tp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in lay['planets']): return None
    if np.hypot(*(tp - np.asarray(lay['ship']))) < 60: return None
    lay['turret'] = [dict(p=[round(tp[0]), round(tp[1])], kind='shell', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                          phase=round(float(rng.integers(0, PER))/60, 4))]
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        k += 1; cs = score(lay)
        if cs: print(cs, json.dumps(lay), flush=True)
    print('n', k, 'time', round(time.time() - t0, 1))
