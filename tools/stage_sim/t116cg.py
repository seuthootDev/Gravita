# T116c Stage 68 배치 생성(sim29, t116ag 틀): 출발(행성 M 영향권 안에서 휘며) → 밀기(A, N) → 서리 행성 영역(속도 잃음)을 스침 →
#  빙결탄 길이 길을 가로지름(맞으면 0.5초 그 자리 멈춤 = 시간 잃음) → 레이저 빔이 멈출 수 있는 자리를 가로지름 → Goal 칸.
#  포대 주기 240(빙결·레이저 같은 박자). 표 = L(0~239, STEPL) × A × N.
#  칸 조건: 방치·꾹(A 0)·톡 WIN 0, 출발 창 60~WLMAX, 빙결 무효 WIN이 30% 넘게 달라짐, **서리 무효 WIN ≥ FR배(지름길)**,
#  중력 끔 WIN ≤ 25%. 정밀 단계(Goal 반경 26+REACH) 뒤 레이저를 "빙결로 멈춘 자리"(없으면 WIN 궤적 Goal 앞)에 가로질러 두고
#  레이저 무효 차이 ≥ 30%(또는 창 + GAIN), 서리 무효 지름길 그대로인지 다시 잰다.
#  사용: python t116cg.py <seed> <초>   → 줄마다 [EXACT ...] + 배치 json
import os, sys, json, time, numpy as np
import sim29 as S
from t111g import with_item, circ, bands, seg_clear
from t116ag import at_L, grid, cover, Ls, As, STEPL, AST, MAXF, GR
WLMAX = int(os.environ.get('WLMAX', 230)); GAIN = int(os.environ.get('GAIN', 30)); FR = float(os.environ.get('FR', 1.8))
MINW = int(os.environ.get('MINW', 80))
FLO = float(os.environ.get('FLO', -110)); FHI = float(os.environ.get('FHI', 0))
J0A = int(os.environ.get('J0A', 5)); J0B = int(os.environ.get('J0B', 20))
VAR = float(os.environ.get('VAR', 0.3))
FR0 = float(os.environ.get('FR0', 1.4))
AMIN = int(os.environ.get('AMIN', 12)); NB = int(os.environ.get('NB', 2)); PER = 240
DBG = dict(n=0, c=0, w=0, t=0, f=0, pos=0, o=0, ex=0, las=0)
RNG = np.random.default_rng(int(os.environ.get('LSEED', 0))); LTRY = int(os.environ.get('LTRY', 8))


def frost_off(lay):
    return dict(lay, planets=[dict(p, item='ability_off') if p.get('ab') == 'ice' else p for p in lay['planets']])


def tur_off(lay, kind):
    return dict(lay, turret=[dict(t, item='ability_off') if t['kind'] == kind else t for t in lay['turret']])


def exact(lay, goals, AA, NN, keep=False):
    # (goal, L, 원소) Goal 닿음 + keep이면 goal마다 WIN 궤적 몇 개(빙결 멈춘 자리 포함)
    H = np.zeros((len(goals), len(Ls), len(AA)), bool); PS = [[] for _ in goals]; FZ = np.zeros((len(Ls), len(AA)), bool)
    for i, L in enumerate(Ls):
        o = S.run(at_L(dict(lay, G=None, star=None), int(L)), AA, AA + NN, L=0, maxf=MAXF, trace=True, shift=int(L))
        X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']]); dead = o['fr']; FZ[i] = o['frz_n'] > 0
        al = np.arange(len(X))[:, None] < np.where(dead > 0, dead - 1, 10**6)[None, :]
        for g, (gx, gy) in enumerate(goals):
            hit = al & (np.hypot(X - gx, Y - gy) < GR); H[g, i] = hit.any(0)
            if keep:
                for e in np.where(H[g, i])[0][:6]:
                    f1 = int(np.argmax(hit[:, e])); P = np.c_[X[:f1 + 1, e], Y[:f1 + 1, e]]
                    st = np.where((np.abs(np.diff(P, axis=0)).sum(1) == 0))[0]  # 멈춘 프레임(빙결)
                    PS[g].append((P, int(st[0]) if len(st) else -1))
    exact.PS = PS; exact.FZ = FZ
    return H


def score(lay):
    DBG['n'] += 1
    nf = int(round(lay['fuel']*60)); Ns, AA, NN = grid(nf); sh = (len(Ls), len(As), len(Ns))
    M = cover(lay, AA, NN, clear=True).reshape(*sh, -1); M0 = cover(lay, AA, NN).reshape(*sh, -1)
    bad0 = M0[:, :, 0].any((0, 1)) | M0[:, 0, -1].any(0) | M0[:, :, 1].any((0, 1))
    cand = M.any((0, 1, 2)) & ~bad0
    nm_ = M.reshape(len(Ls)*len(AA), -1).sum(0); n0_ = M0.reshape(len(Ls)*len(AA), -1).sum(0); cand &= n0_ <= 1.3*nm_
    if not cand.any(): return []
    DBG['c'] += 1
    win = M.any((1, 2)); wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    if os.environ.get('DEBW'): print('wl', np.bincount(wl[cand]//STEPL, minlength=25).tolist(), flush=True)
    cand &= wl >= 60  # 창 상한은 레이저를 둔 뒤 잰다
    if not cand.any(): return []
    DBG['w'] += 1
    Mt = cover(tur_off(lay, 'freeze'), AA, NN).reshape(len(Ls)*len(AA), -1).sum(0)
    cand &= np.abs(Mt/np.maximum(nm_, 1) - 1) >= 0.3
    if not cand.any(): return []
    DBG['t'] += 1
    Mf = cover(frost_off(lay), AA, NN).reshape(len(Ls)*len(AA), -1).sum(0)
    cand &= Mf >= FR0*np.maximum(nm_, 1)
    if not cand.any(): return []
    DBG['f'] += 1
    Mg = cover(lay, AA, NN, grav=False).reshape(len(Ls)*len(AA), -1).sum(0)
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % 48)*24 + 12, (c//48)*24 + 12
        if not (70 < x < 1080 and 70 < y < 580) or (x < 380 and y < 140): continue
        DBG['p1'] = DBG.get('p1', 0) + 1
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
        if np.hypot(x - lay['turret'][0]['p'][0], y - lay['turret'][0]['p'][1]) < 70: continue
        DBG['p2'] = DBG.get('p2', 0) + 1
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 180 or Mg[c] > 0.25*nm_[c]: continue
        DBG['p3'] = DBG.get('p3', 0) + 1
        b = bands(As[M[..., c].any((0, 2))], AST)
        if len(b) > NB or b[0][0] < AMIN: continue
        DBG['pos'] += 1
        out.append((float(min(wl[c], 150)/3 + min(Mf[c]/max(nm_[c], 1), 4)*15 + min(abs(Mt[c]/max(nm_[c], 1) - 1), 1.5)*20), x, y))
    out.sort(key=lambda r: -r[0]); out = out[:4]
    if not out: return []
    DBG['o'] += 1
    goals = [(r[1], r[2]) for r in out]
    H = exact(lay, goals, AA, NN, keep=True).reshape(len(goals), *sh); PS = exact.PS; FZ = exact.FZ.reshape(sh)
    Ht = exact(tur_off(lay, 'freeze'), goals, AA, NN).reshape(H.shape)
    Hf = exact(frost_off(lay), goals, AA, NN).reshape(H.shape)
    ex = []
    for g, (gx, gy) in enumerate(goals):
        W = H[g]
        if not W.any() or W[:, :, 0].any() or W[:, 0, -1].any() or W[:, :, 1].any(): continue
        base = W.sum(); w0 = circ(W.any((1, 2)))*STEPL
        fz = (W & FZ).sum()/base
        if os.environ.get('DEB'): print(' pre', gx, gy, w0, int(base), round(float(Hf[g].sum()/max(base,1)), 2), round(float(Ht[g].sum()/max(base,1)), 2), round(float(fz), 2), flush=True)
        if w0 < 60 or base < MINW or Hf[g].sum() < FR*base or fz < 0.1: continue
        DBG['ex'] += 1
        if os.environ.get('DEB'): print(' ex', gx, gy, w0, int(base), round(float(Hf[g].sum()/base), 2), round(float(Ht[g].sum()/base), 2), round(float(fz), 2), flush=True)
        for _ in range(LTRY):
            l2 = add_laser(lay, PS[g], (gx, gy))
            if l2 is None: continue
            Hb = exact(l2, [(gx, gy)], AA, NN).reshape(sh); b2 = Hb.sum()
            if b2 < MINW*0.6 or Hb[:, :, 0].any() or Hb[:, 0, -1].any(): continue
            wl_ = circ(Hb.any((1, 2)))*STEPL; ld = 1 - b2/base
            if os.environ.get('DEB'): print('  las0', w0, wl_, int(b2), round(float(ld), 2), flush=True)
            if not (60 <= wl_ <= WLMAX) or not (w0 - wl_ >= GAIN or ld >= 0.3): continue
            Hbf = exact(frost_off(l2), [(gx, gy)], AA, NN).reshape(sh); Hbt = exact(tur_off(l2, 'freeze'), [(gx, gy)], AA, NN).reshape(sh)
            fr_ = Hbf.sum()/b2; td = Hbt.sum()/b2 - 1
            if os.environ.get('DEB'): print('  las', wl_, int(b2), round(float(ld), 2), round(float(fr_), 2), round(float(td), 2), flush=True)
            pl = Hb.sum((1, 2)); var = float(pl.std()/max(pl.mean(), 1e-9))
            if os.environ.get('DEB'): print('  var', round(var, 2), flush=True)
            if fr_ < FR or abs(td) < 0.3 or var < VAR: continue
            DBG['las'] += 1
            hr = Hb[:, :, -1].sum()/max(Hb.any(2).sum(), 1)
            ex.append(('EXACT', lay['fuel'], round(var, 2), wl_, w0, int(b2), round(float(ld), 2), round(float(fr_), 2), round(float(td), 2), round(float(hr), 2),
                       bands(As[Hb.any((0, 2))], AST), gx, gy, json.dumps(l2['turret'][-1])))
            break
    return ex


def add_laser(lay, paths, G):
    # 레이저: 빙결로 멈춘 자리(있으면) 또는 WIN 궤적 Goal 앞 20~90프레임 자리를 가로지름
    if not paths: return None
    rng = RNG; P, fz = paths[int(rng.integers(len(paths)))]
    if len(P) < 30: return None
    if fz > 2 and rng.random() < 0.7: jl = min(fz + int(rng.integers(-6, 7)), len(P) - 2)
    else: jl = len(P) - int(rng.integers(20, min(90, len(P) - 3)))
    if jl < 2: return None
    q = P[jl]; tv = P[min(jl + 3, len(P) - 1)] - P[jl - 2]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (60 < q[0] < 1090 and 60 < q[1] < 590): return None
    dev = rng.choice([-1, 1])*float(rng.uniform(np.pi/3, np.pi/2))
    ang = np.arctan2(tv[1], tv[0]) + dev; bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(100, 260)); lp = q - bd*d0
    if not (30 < lp[0] < 1122 and 30 < lp[1] < 618): return None
    reach = d0 + float(rng.uniform(60, 200)); e = lp + bd*reach
    if not seg_clear(lp, e, lay['planets'], margin=-10): return None
    if any(np.hypot(*(lp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in lay['planets']): return None
    if np.hypot(*(lp - np.asarray(lay['ship']))) < 80 or np.hypot(*(lp - np.asarray(lay['turret'][0]['p']))) < 60: return None
    if np.hypot(lp[0] - G[0], lp[1] - G[1]) < 70: return None
    return dict(lay, turret=lay['turret'] + [dict(p=[round(lp[0]), round(lp[1])], kind='laser', aim=round(float(np.degrees(ang)), 1), reach=round(reach),
                                                   period=PER, phase=round(float(rng.integers(0, PER))/60, 4))])


def gen(rng):
    cp = 1; bp, Rp, st = S.PLANET[cp][:3]
    pp = rng.uniform([280, 170], [850, 480])
    r0 = rng.uniform(bp + 50, Rp*0.95); th = rng.uniform(0, 2*np.pi)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590) or (sx < 380 and sy < 140): return None
    vc = np.sqrt(st/r0); spd = vc*rng.uniform(0.7, 1.2); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.5, 0.3)
    t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
    v = (t*np.cos(tilt) + rad*np.sin(tilt))*spd
    fuel = float(rng.choice([0.75, 1.0, 1.25])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])])],
               G=None, star=None, turret=[])
    a = int(rng.integers(AMIN, 80)); n = nf

    def path(l):
        o = S.run(l, [a], [a + n], L=0, maxf=MAXF, trace=True)
        P = np.array([(t_[0][0], t_[1][0]) for t_ in o['tr']]); end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
        return P, min(end, len(P))
    P, end = path(lay)
    # 서리 행성: 밀기 뒤 길 곁(서리 영역 경계가 길에서 -60~+20 → 길이 영역을 스침)
    jf = int(rng.integers(a + n, a + n + 120))
    if jf + 2 >= end: return None
    q = P[jf]; tv = P[jf + 1] - P[jf - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
    fc = int(rng.choice([0, 1])); bf = S.PLANET[fc][0]
    fp = q + nv*rng.choice([-1, 1])*(bf + S.FROST_MARGIN + float(rng.uniform(FLO, FHI)))
    if not (90 < fp[0] < 1060 and 90 < fp[1] < 560) or np.hypot(*(fp - pp)) < bp + bf + 140: return None
    lay['planets'].append(dict(cls=fc, p=[round(fp[0]), round(fp[1])], ab='ice'))
    P, end = path(lay)
    # 빙결탄 길: 기준 길(밀기 앞 ~ 서리 뒤) 한 점을 가로지름
    j0 = int(rng.integers(J0A, a + J0B))
    if j0 + 2 >= end: return None
    q = P[j0]; tv = P[j0 + 1] - P[j0 - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (80 < q[0] < 1070 and 80 < q[1] < 570): return None
    dev = rng.choice([-1, 1])*float(rng.uniform(0, np.pi/2))
    ang = np.arctan2(-tv[1], -tv[0]) + dev; bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(110, 300)); tp = q - bd*d0
    if not (40 < tp[0] < 1110 and 40 < tp[1] < 608): return None
    reach = d0 + float(rng.uniform(60, 260)); e = tp + bd*reach
    if not seg_clear(tp, e, lay['planets'], margin=-10): return None
    if any(np.hypot(*(tp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in lay['planets']): return None
    if np.hypot(*(tp - np.asarray(lay['ship']))) < 60: return None
    lay['turret'] = [dict(p=[round(tp[0]), round(tp[1])], kind='freeze', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                          phase=round(float(rng.integers(0, PER))/60, 4))]
    if int(S.run(lay, [0], [0], L=0, maxf=1800)['res'][0]) in (0, 1): return None  # 방치는 실패해야
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time()
    while time.time() - t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        cs = score(lay)
        if cs: print(cs, json.dumps(lay), flush=True)
    print('n', DBG, 'time', round(time.time() - t0, 1))
