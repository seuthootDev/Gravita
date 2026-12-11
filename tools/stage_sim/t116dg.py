# T116d Stage 69 배치 생성(sim29, t116bg 틀): 행성 M 영향권 안 출발 → 밀기 1(A1, N1)로 탱크를 비우며 휘는 길 → 급유 캡슐 길이
#  그 길을 가로지름(기준 길에서 캡슐이 닿는 위상) → 급유 뒤 밀기 2(A2 = 급유 + 1, N2) → 마그네타 영역에서 꺾임 → Goal 칸.
#  봉인탄 길은 캡슐 앞 길(밀기 1 뒤 ~ 캡슐)을 마주 보며 가로지른다(맞으면 1초 잠김 → 밀기 2를 못 함).
#  급유선·봉인탄·SGR 주기 300(같은 박자). L마다 포대 위상과 마그네타 shift를 같이 옮긴다.
#  Goal 칸 조건(t116bg와 같음): 탱크 안 입력(1차·탱크 안 두 번)은 안 닿음, 방치 실패, 출발 창 ≥ 60+GAIN.
#  정밀(Goal 반경 26+REACH): 봉인 무효·마그네타 무효 WIN 차이 ≥ DIF, 마그네타 약화(gravity_down) WIN ≥ FR배.
#  사용: python t116dg.py <seed> <초>   → 줄마다 [EXACT ...] + 배치 json
import os, sys, json, time, numpy as np
import sim29 as S
from t111g import with_item, circ, seg_clear
from t116bg import trace_xy, cells, C, NX, NY, GR
PER = 300
STEPL = int(os.environ.get('STEPL', 10)); Ls = np.arange(0, PER, STEPL)
AST = int(os.environ.get('AST', 4)); AMAX = int(os.environ.get('AMAX', 96)); As = np.arange(0, AMAX + 1, AST)
N2ST = int(os.environ.get('N2ST', 2)); CFMAX = int(os.environ.get('CFMAX', 150)); MAXF = int(os.environ.get('MAXF', 900))
GAIN = int(os.environ.get('GAIN', 0)); DIF = float(os.environ.get('DIF', 0.3)); FR = float(os.environ.get('FR', 1.5)); SOFF = int(os.environ.get('SOFF', 8)); SDIF = float(os.environ.get('SDIF', 0.15)); HEAD = float(os.environ.get('HEAD', 0.7))
N1ST = int(os.environ.get('N1ST', 3)); NFS = np.arange(int(os.environ.get('NF0', 30)), int(os.environ.get('NF1', 66)) + 1, 3)
DBG = dict(n=0, idle=0, cap=0, w=0, f=0, o=0)


def at_L(lay, L):
    sh = lambda ph, per: ((round(ph*60) + L) % per)/60.0
    return dict(lay, turret=[dict(t, phase=sh(t['phase'], t['period'])) for t in lay.get('turret', [])])


def run_L(lay, L, A, B, **kw):
    return S.run(at_L(lay, int(L)), A, B, L=0, maxf=MAXF, shift=int(L), **kw)


def seal_off(lay):
    return dict(lay, turret=[dict(t, item='ability_off') if t['kind'] == 'shell' else t for t in lay['turret']])


def mag_item(lay, it):
    return dict(lay, planets=[dict(p, item=it) if p.get('ab') == 'magnetar' else p for p in lay['planets']])


def two_pass(lay, L, AA, NN, n2max):
    lL = dict(lay, G=None, star=None)
    o1 = run_L(lL, L, AA, AA + NN, trace=True)
    X1, Y1, al1, Fu = trace_xy(o1)
    if X1 is None or X1.shape[0] < 2: return (None, None, None), None
    inc = np.diff(Fu, axis=0) > 1e-9
    has = inc.any(0); cf = np.where(has, inc.argmax(0) + 1, -1); has &= cf <= AA + NN + CFMAX
    idx = np.where(has)[0]
    N2s = np.arange(N2ST, n2max + 1, N2ST)
    if len(idx) == 0: return (X1, Y1, al1), None
    I = np.repeat(idx, len(N2s)); NN2 = np.tile(N2s, len(idx)); A2 = cf[I] + 1
    o2 = run_L(lL, L, AA[I], AA[I] + NN[I], A2=A2, B2=A2 + NN2, trace=True)
    X2, Y2, al2, _ = trace_xy(o2)
    return (X1, Y1, al1), (X2, Y2, al2, I, NN2, o2, NN[I])


def exact(lay, goals, nf, n2max):
    AA, NN = np.meshgrid(As, np.unique(np.r_[np.arange(0, nf + 1, 3), nf]), indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    W2 = np.zeros((len(goals), len(Ls))); W1 = np.zeros((len(goals), len(Ls)))
    for i, L in enumerate(Ls):
        p1, p2 = two_pass(lay, L, AA, NN, n2max)
        X1, Y1, al1 = p1
        if X1 is not None:
            for g, (gx, gy) in enumerate(goals): W1[g, i] = (al1 & (np.hypot(X1 - gx, Y1 - gy) < GR)).any(0).sum()
        if p2 is None or p2[0] is None: continue
        X2, Y2, al2, I, NN2, o2, N1x = p2; over = N1x + NN2 > nf
        for g, (gx, gy) in enumerate(goals):
            h0 = (al2 & (np.hypot(X2 - gx, Y2 - gy) < GR)).any(0); W1[g, i] += (h0 & ~over).sum(); W2[g, i] = (h0 & over).sum()
    return W2, W1


def score(lay):
    for L in Ls[::3]:
        o = run_L(lay, L, [0], [0])
        if int(o['res'][0]) in (0, 1): return []
    DBG['idle'] += 1
    big = dict(lay, fuel=4.0)
    N1s = np.arange(0, NFS.max() + 1, N1ST); AA, NN = np.meshgrid(As, N1s, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    caps = np.round(NFS*S.CAP_RATIO).astype(int); n2max = int(caps.max()) + NFS.max()//2
    VAL = np.zeros((len(NFS), len(Ls), NX*NY), bool); INV = np.zeros((len(NFS), NX*NY), bool); ncap = 0
    for i, L in enumerate(Ls):
        p1, p2 = two_pass(big, L, AA, NN, n2max)
        if p1[0] is None: continue
        D1 = cells(*p1)
        for j, nf in enumerate(NFS): INV[j] |= D1[NN <= nf].any(0)
        if p2 is None: continue
        ncap += 1
        D2 = cells(p2[0], p2[1], p2[2]); N1x = p2[6]; N2x = p2[4]
        for j, nf in enumerate(NFS):
            ok1 = N1x <= nf
            INV[j] |= D2[ok1 & (N1x + N2x <= nf)].any(0)
            VAL[j, i] = D2[ok1 & (N1x + N2x > nf) & (N2x <= nf - N1x + caps[j])].any(0)
    if ncap == 0: return []
    DBG['cap'] += 1
    best = []
    for j, nf in enumerate(NFS):
        cand = VAL[j].any(0) & ~INV[j]
        for c in np.where(cand)[0]:
            wl = circ(VAL[j, :, c])*STEPL
            if wl < 60 + GAIN: continue
            x, y = (c % NX)*C + C//2, (c//NX)*C + C//2
            if not (70 < x < 1080 and 70 < y < 580) or (x < 380 and y < 140): continue
            if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
            if any(np.hypot(x - t['p'][0], y - t['p'][1]) < 70 for t in lay['turret']): continue
            if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 220: continue
            best.append((wl, int(nf), x, y))
    if not best: return []
    DBG['w'] += 1
    best.sort(key=lambda r: -r[0])
    pick = []
    for r in best:
        if all(np.hypot(r[2] - q[2], r[3] - q[3]) > 60 for q in pick): pick.append(r)
        if len(pick) == 3: break
    ex = []
    for (_, nf, gx, gy) in pick: ex += finish(dict(lay, fuel=round(nf/60, 4)), [(gx, gy)])
    if ex: DBG['o'] += 1
    return ex


def finish(lay, goals):
    nf = int(round(lay['fuel']*60)); n2max = int(round(nf*S.CAP_RATIO)) + 6
    W2, W1 = exact(lay, goals, nf, n2max)
    ex = []
    for g, (gx, gy) in enumerate(goals):
        base = W2[g].sum()
        if W1[g].sum() > 0 or base == 0: continue
        w0 = circ(W2[g] > 0)*STEPL
        if w0 < 60 + GAIN: continue
        DBG['f'] += 1
        Ws, _ = exact(seal_off(lay), [(gx, gy)], nf, n2max); sd = Ws.sum()/base - 1
        if os.environ.get('DEB'): print('  dbg', gx, gy, 'w0', w0, 'seal', round(float(sd), 2), int(base), flush=True)
        if abs(sd) < SDIF: continue
        Wm, _ = exact(mag_item(lay, 'ability_off'), [(gx, gy)], nf, n2max); md = Wm.sum()/base - 1
        if abs(md) < DIF: continue
        Ww, Ww1 = exact(mag_item(lay, 'gravity_down'), [(gx, gy)], nf, n2max); wr = (Ww.sum() + Ww1.sum())/base
        ww = circ((Ww + Ww1)[0] > 0)*STEPL
        if os.environ.get('DEB'): print('  dbg2 mag', round(float(md), 2), 'weak', round(float(wr), 2), ww, flush=True)
        if wr < FR: continue
        ex.append(('EXACT', lay['fuel'], w0, int(base), round(float(sd), 2), round(float(md), 2), round(float(wr), 2), ww, gx, gy))
    return ex


def gen(rng):
    cp = 1; bp, Rp, st = S.PLANET[cp][:3]
    pp = rng.uniform([250, 160], [800, 480])
    r0 = rng.uniform(bp + 50, Rp*0.95); th = rng.uniform(0, 2*np.pi)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590) or (sx < 380 and sy < 140): return None
    vc = np.sqrt(st/r0); spd = vc*rng.uniform(0.7, 1.2); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.5, 0.3)
    t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
    v = (t*np.cos(tilt) + rad*np.sin(tilt))*spd
    fuel = float(rng.choice([0.5, 0.75, 1.0])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])])],
               G=None, star=None, turret=[])
    a = int(rng.integers(4, 50)); n = nf

    def path(l, **kw):
        o = S.run(l, [a], [a + n], L=0, maxf=MAXF, trace=True, **kw)
        P = np.array([(t_[0][0], t_[1][0]) for t_ in o['tr']]); end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
        return P, min(end, len(P)), o
    P, end, _ = path(lay)
    # 캡슐: 밀기 1 끝 뒤 10~90프레임 자리를 가로지르고, 그 프레임에 닿게 위상
    jc = a + n + int(rng.integers(10, 90))
    if jc + 2 >= end: return None
    q = P[jc]; tv = P[jc + 1] - P[jc - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (80 < q[0] < 1070 and 80 < q[1] < 570): return None
    if rng.random() < HEAD:  # 마주 보기: 캡슐이 길을 거슬러 와서 L이 달라도 만나는 자리만 미끄러짐
        dev = np.pi + float(rng.uniform(-0.4, 0.4))
    else:
        dev = rng.choice([-1, 1])*float(rng.uniform(np.pi/4, np.pi/2))
    ang = np.arctan2(tv[1], tv[0]) + dev; bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(150, 380)); tp = q - bd*d0
    if not (30 < tp[0] < 1122 and 30 < tp[1] < 618): return None
    if np.hypot(*(tp - np.asarray(lay['ship']))) < 80: return None
    reach = d0 + float(rng.uniform(80, 240)); e = tp + bd*reach
    if not seg_clear(tp, e, lay['planets'], margin=-10): return None
    g_hit = 30 + int(round((d0 - S.TU_BODY)/(S.CAP_SPEED/60)))
    lay['turret'].append(dict(p=[round(tp[0]), round(tp[1])], kind='tanker', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                              phase=round(float((g_hit - jc) % PER)/60, 4)))
    n2 = int(round(nf*S.CAP_RATIO))
    o = S.run(lay, [a], [a + n], L=0, A2=[jc + 1], B2=[jc + 1 + n2], maxf=MAXF, trace=True)
    if int(o['cap_n'][0]) == 0: return None
    cfr = int(np.argmax(np.diff([t_[4][0] for t_ in o['tr']]) > 1e-9)) + 1
    P2 = np.array([(t_[0][0], t_[1][0]) for t_ in o['tr']]); end2 = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P2)
    # 마그네타: 밀기 2 끝 뒤 길 곁
    i = cfr + 1 + n2 + int(rng.integers(10, 60))
    if i + 2 >= min(end2, len(P2)): return None
    tv = P2[i + 1] - P2[i - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    mb = S.PLANET[0][0]; zr = mb + S.MGR_MARGIN; side = int(rng.choice([-1, 1]))
    off = side*float(rng.uniform(mb + 10, mb + 60)); mx, my = P2[i] + np.array([-tv[1], tv[0]])*off
    if not (110 < mx < 1050 and 110 < my < 540) or np.hypot(mx - pp[0], my - pp[1]) < zr + bp + 40: return None
    if np.hypot(mx - sx, my - sy) < zr + 40 or np.hypot(mx - tp[0], my - tp[1]) < zr + 30: return None
    lay['planets'].append(dict(cls=0, p=[round(mx), round(my)], ab='magnetar', spin=-side, phase=round(float(rng.integers(0, PER))/60, 4)))
    # 봉인탄: 캡슐 앞 길(밀기 1 끝 ~ 캡슐 5프레임 전)을 마주 보며 가로지름, 기준 길에서 그 근처 박자
    js = int(rng.integers(a + n//2, jc - 4)) if jc - 4 > a + n//2 else None
    if js is None: return None
    q = P[js]; tv = P[js + 1] - P[js - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    ang = np.arctan2(-tv[1], -tv[0]) + rng.choice([-1, 1])*float(rng.uniform(0.35, 1.1)); bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(120, 320)); sp = q - bd*d0
    if not (30 < sp[0] < 1122 and 30 < sp[1] < 618): return None
    if np.hypot(*(sp - np.asarray(lay['ship']))) < 80 or np.hypot(*(sp - tp)) < 60: return None
    if any(np.hypot(*(sp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in lay['planets']): return None
    reach = d0 + float(rng.uniform(60, 200)); e = sp + bd*reach
    if not seg_clear(sp, e, lay['planets'], margin=-10): return None
    g_s = 30 + int(round((d0 - S.TU_BODY)/(S.SHELL_SPEED/60))) + int(rng.integers(-SOFF, SOFF + 1))
    lay['turret'].append(dict(p=[round(sp[0]), round(sp[1])], kind='shell', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
                              phase=round(float((g_s - js) % PER)/60, 4)))
    # T116d: 마그네타를 둔 뒤 모든 포대 선을 모든 천체 몸체 + 12 밖으로 다시 확인(e2 캡슐 선이 마그네타 몸체를 지났음)
    for t_ in lay['turret']:
        a_ = np.radians(t_['aim']); p0 = np.asarray(t_['p'], float)
        if not seg_clear(p0, p0 + np.array([np.cos(a_), np.sin(a_)])*t_['reach'], lay['planets'], margin=12): return None
    return lay


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2]); t0 = time.time(); kk = 0
    while time.time() - t0 < secs:
        lay = gen(rng)
        if lay is None: continue
        kk += 1; DBG['n'] = kk; cs = score(lay)
        if cs: print(cs, json.dumps(lay), flush=True)
    print('n', kk, DBG, 'time', round(time.time() - t0, 1))
