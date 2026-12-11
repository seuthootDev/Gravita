# T111 Stage 61 배치 생성(sim28): 출발(행성 M 영향권 안에서 휘며) → 밀기(A, N) → 마그네타(바깥 꺾임) → 꺾인 길을 레이저 빔이 가로지름 → Goal 칸.
#  표 = L(출발 프레임 0~299, STEPL) × A(출발 뒤 밀기 시작) × N(길이). L마다 run을 나눠 마그네타 shift와 포대 위상을 같이 옮긴다
#  (sim28 shift는 포대를 안 옮김). 포대 주기 = SGR 주기 300.
#  칸 조건: 방치·꾹·톡 WIN 0 · WIN A 띠 하나 · 출발 창(원형) 60~WLMAX · 포대 무효 창 ≥ 창 + LGAIN · 마그네타 무효 WIN ≤ MOFF × 기본 ·
#  WIN은 마그네타 영역 MGRMIN프레임 이상·행성 몸체 + CLEAR 밖 · 중력 끔 ≤ 25% · 연료 2/3 이상 WIN 있음.
#  사용: python t111g.py <seed> <초>  → 줄마다 [점수, 창, 칸 x, y, WIN, 무효창, a0, a1, 마그무효비] + 배치 json.
import os, sys, json, time, numpy as np
import sim28 as S
C = 24; NX, NY = 48, 27; R = 44.0; k = int(np.ceil(R/C))
DISK = [(dy, dx) for dy in range(-k, k + 1) for dx in range(-k, k + 1) if np.hypot(dx, dy)*C <= R]
PER = 300
STEPL = int(os.environ.get('STEPL', 10)); Ls = np.arange(0, PER, STEPL)
AST = int(os.environ.get('AST', 4)); AMAX = int(os.environ.get('AMAX', 120)); As = np.arange(0, AMAX + 1, AST)
AMIN = int(os.environ.get('AMIN', 16)); MGRMIN = int(os.environ.get('MGRMIN', 12)); CLEAR = float(os.environ.get('CLEAR', 20))
AW = int(os.environ.get('AW', 10)); AWMAX = int(os.environ.get('AWMAX', 60)); WLMAX = int(os.environ.get('WLMAX', 220))
LGAIN = int(os.environ.get('LGAIN', 40)); MOFF = float(os.environ.get('MOFF', 0.5)); MAXF = int(os.environ.get('MAXF', 900))


def grid(nf):
    Ns = np.unique(np.r_[0, 2, np.linspace(0, nf, 7).round().astype(int)])
    AA, NN = np.meshgrid(As, Ns, indexing='ij')
    return Ns, AA.ravel(), NN.ravel()


def at_L(lay, L):
    return dict(lay, turret=[dict(t, phase=(round(t['phase']*60) + L)/60.0) for t in lay.get('turret', [])])


def with_item(lay, key, k, it):
    xs = [dict(p) for p in lay[key]]; xs[k]['item'] = it
    return dict(lay, **{key: xs})


def cover(lay, AA, NN, mgr=False, **kw):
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
        if mgr:
            ok = o['mgr_f'] >= MGRMIN
            if len(o['tr']):
                X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
                al = np.arange(len(X))[:, None] < np.where(dead > 0, dead - 1, 10**6)[None, :]
                for p in lay['planets']:
                    dm = np.where(al, np.hypot(X - p['p'][0], Y - p['p'][1]), 1e9).min(0); ok &= dm >= S.PLANET[p['cls']][0] + CLEAR
            D &= ok[:, None]
        out.append(D)
    return np.array(out)  # (L, AN, cells)


def circ(ok):
    n = len(ok)
    if ok.all(): return n
    b = r = 0
    for i in range(2*n):
        r = r + 1 if ok[i % n] else 0; b = max(b, min(r, n))
    return b


def bands(a, gap):
    r = np.unique(a)
    if len(r) == 0: return []
    out = []; s = p = int(r[0])
    for x in r[1:]:
        x = int(x)
        if x > p + gap: out.append((s, p)); s = x
        p = x
    out.append((s, p)); return out


def score(lay):
    nf = int(round(lay['fuel']*60)); Ns, AA, NN = grid(nf); sh = (len(Ls), len(As), len(Ns))
    M = cover(lay, AA, NN, mgr=True).reshape(*sh, -1)
    M0 = cover(lay, AA, NN).reshape(*sh, -1)
    bad0 = M0[:, :, 0].any((0, 1)) | M0[:, 0, -1].any(0) | M0[:, :, 1].any((0, 1))
    cand = M.any((0, 1, 2)) & ~bad0
    nm_ = M.reshape(len(Ls)*len(AA), -1).sum(0); n0_ = M0.reshape(len(Ls)*len(AA), -1).sum(0); cand &= n0_ <= 1.3*nm_
    if not cand.any(): return []
    win = M.any((1, 2))
    wl = np.array([circ(win[:, c]) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= (wl >= 60) & (wl <= WLMAX)
    if not cand.any(): return []
    Mt = cover(with_item(lay, 'turret', 0, 'ability_off'), AA, NN).reshape(*sh, -1)
    wt = np.array([circ(Mt[:, :, :, c].any((1, 2))) if cand[c] else 0 for c in range(M.shape[-1])])*STEPL
    cand &= wt >= wl + LGAIN
    if not cand.any(): return []
    Mm = cover(with_item(lay, 'planets', 1, 'ability_off'), AA, NN).reshape(len(Ls)*len(AA), -1).sum(0)
    Mg = cover(lay, AA, NN, grav=False).reshape(len(Ls)*len(AA), -1).sum(0)
    out = []
    for c in np.where(cand)[0]:
        x, y = (c % NX)*C + 12, (c//NX)*C + 12
        if not (70 < x < 1080 and 70 < y < 580) or (x < 380 and y < 140): continue
        if any(np.hypot(x - p['p'][0], y - p['p'][1]) < S.PLANET[p['cls']][0] + 70 for p in lay['planets']): continue
        t = lay['turret'][0]
        if np.hypot(x - t['p'][0], y - t['p'][1]) < 70: continue
        if np.hypot(x - lay['ship'][0], y - lay['ship'][1]) < 180: continue
        if Mg[c] > 0.25*nm_[c] or Mm[c] > MOFF*nm_[c]: continue
        W = M[..., c]
        if not W[:, :, Ns >= 2*nf/3].any(): continue
        b = bands(As[W.any((0, 2))], AST)
        if len(b) != 1 or b[0][0] < AMIN: continue
        a0, a1 = b[0]
        if a1 - a0 < AW or a1 - a0 > AWMAX: continue
        sc = min(a1 - a0, 40)*2 + min(wl[c], 150)/3 + min(wt[c] - wl[c], 120)/2 + (1 - Mm[c]/max(nm_[c], 1))*30
        out.append((round(float(sc)), int(wl[c]), x, y, int(nm_[c]), int(wt[c]), a0, a1, round(float(Mm[c]/max(nm_[c], 1)), 2)))
    out.sort(key=lambda r: -r[0]); return out[:3]


def seg_clear(p0, p1, planets, margin=20):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); d = p1 - p0; L2 = d @ d
    for p in planets:
        q = np.asarray(p['p'], float); u = np.clip((q - p0) @ d/L2, 0, 1)
        if np.hypot(*(p0 + u*d - q)) < S.PLANET[p['cls']][0] + margin: return False
    return True


def gen(rng):
    cp = 1; bp, Rp, st = S.PLANET[cp][:3]
    pp = rng.uniform([300, 180], [850, 470])
    r0 = rng.uniform(bp + 50, Rp*0.95); th = rng.uniform(0, 2*np.pi)
    sx, sy = pp + r0*np.array([np.cos(th), np.sin(th)])
    if not (60 < sx < 1090 and 60 < sy < 590) or (sx < 380 and sy < 140): return None
    vc = np.sqrt(st/r0); spd = vc*rng.uniform(0.7, 1.2); dirn = rng.choice([-1, 1]); tilt = rng.uniform(-0.5, 0.3)
    t = np.array([-np.sin(th), np.cos(th)])*dirn; rad = np.array([np.cos(th), np.sin(th)])
    v = (t*np.cos(tilt) + rad*np.sin(tilt))*spd
    fuel = float(rng.choice([0.5, 0.75, 1.0])); nf = int(round(fuel*60))
    lay = dict(fuel=fuel, ship=[round(sx), round(sy)], v0=[round(v[0]), round(v[1])], planets=[dict(cls=cp, p=[round(pp[0]), round(pp[1])])], G=None, star=None)
    a = int(rng.integers(AMIN, 90)); n = int(rng.choice([nf, nf*2//3]))
    o = S.run(lay, [a], [a + n], L=0, maxf=MAXF, trace=True)
    pts = [(x[0], y[0], vx[0], vy[0]) for (x, y, vx, vy, _) in o['tr']]
    dd = int(rng.integers(10, 60)); i = a + n + dd
    end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(pts)
    if i >= min(end, len(pts)): return None
    x, y, vx, vy = pts[i]; spv = np.hypot(vx, vy); ux, uy = vx/spv, vy/spv
    mb = S.PLANET[0][0]; zr = mb + S.MGR_MARGIN; side = int(rng.choice([-1, 1]))
    off = side*float(rng.uniform(mb + 10, mb + 60))
    mx = x - uy*off; my = y + ux*off
    if not (110 < mx < 1050 and 110 < my < 540) or np.hypot(mx - pp[0], my - pp[1]) < zr + bp + 40: return None
    lay['planets'].append(dict(cls=0, p=[round(mx), round(my)], ab='magnetar', spin=-side, phase=round(float(rng.integers(0, PER))/60, 4)))
    # 꺾인 기준 길(같은 a, n) 위, 마그네타 영역을 나온 뒤 한 점을 빔이 가로지름
    o = S.run(lay, [a], [a + n], L=0, maxf=MAXF, trace=True, ability_on=True)
    P = np.array([(t_[0][0], t_[1][0]) for t_ in o['tr']])
    end = int(o['fr'][0]) - 1 if o['fr'][0] > 0 else len(P)
    dz = np.hypot(P[:, 0] - mx, P[:, 1] - my); inz = np.where(dz[:end] < zr)[0]
    if len(inz) < 5: return None
    j0 = inz[-1] + int(rng.integers(8, 40))
    if j0 + 2 >= min(end, len(P)): return None
    q = P[j0]; tv = P[j0 + 1] - P[j0 - 1]; tv = tv/(np.hypot(*tv) + 1e-9)
    if not (80 < q[0] < 1070 and 80 < q[1] < 570): return None
    ang = np.arctan2(tv[1], tv[0]) + rng.choice([-1, 1])*(np.pi/2 + rng.uniform(-0.6, 0.6))
    bd = np.array([np.cos(ang), np.sin(ang)])
    d0 = float(rng.uniform(110, 260)); tp = q - bd*d0
    if not (40 < tp[0] < 1110 and 40 < tp[1] < 608): return None
    reach = d0 + float(rng.uniform(120, 320)); e = tp + bd*reach
    if not seg_clear(tp, e, lay['planets']): return None
    if any(np.hypot(*(tp - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 40 for p in lay['planets']): return None
    lay['turret'] = [dict(p=[round(tp[0]), round(tp[1])], kind='laser', aim=round(float(np.degrees(ang)), 1), reach=round(reach), period=PER,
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
