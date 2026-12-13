# T128b Stage 87 탐색(sim33). 사용: python t128b.py m2 <seed> <초> | ev2 <파일> [q]
#  본 맵 2 = 출발 + 오렌지 행성 M(답) + 중력건(목표 = 그 행성, ×1.5 GUN_F 180f, 주기 PER). L 훑기 = 실제 출발 L(건 위상).
#  좋은 Goal 칸 = 답 WIN 많고, 건 끔(ability_off) 0(강화 창이 있어야 휨), 요소 없이 0, 방치 0, 출발 창(L) 25~75%, 톡·꾹 적음.
import sys, time, json, os, numpy as np
import sim33
import t127a
from t127a import C, W, H, NX, NY
t127a.sim32 = sim33


def cells(lay, AA, NN, L=0, maxf=900, **kw):
    """t127a.cells와 같되 maxf까지 날던 run(fr 0)도 궤적 전부를 센다."""
    A = np.r_[0, L + AA]; B = np.r_[0, L + AA + NN]
    o = sim33.run(lay, A, B, L=L, maxf=maxf, trace=True, **kw)
    tr = o['tr']; n = len(A)
    xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr])
    T = len(tr); fr = np.where(o['fr'] > 0, o['fr'] - L, T); lim = np.minimum(fr, T)
    ok = np.arange(T)[:, None] < lim[None, :]
    cx = np.clip((xs // C).astype(int), 0, NX - 1); cy = np.clip((ys // C).astype(int), 0, NY - 1)
    inside = ok & (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
    m = np.zeros((n, NX, NY), bool)
    for e in range(n):
        s_ = inside[:, e]; m[e, cx[s_, e], cy[s_, e]] = True
    d = m.copy()
    d[:, 1:, :] |= m[:, :-1, :]; d[:, :-1, :] |= m[:, 1:, :]
    m2_ = d.copy(); d[:, :, 1:] |= m2_[:, :, :-1]; d[:, :, :-1] |= m2_[:, :, 1:]   # 8이웃(대각 포함) — Goal 판정 44px
    return d, o
PER = int(os.environ.get('PER', 300))
LS = np.arange(0, PER, 20)
BP = 50.0   # 행성 M 몸체 반경


def rand_m2(rng):
    ship = (float(rng.uniform(70, 220)), float(rng.uniform(130, 520)))
    sp = rng.uniform(float(os.environ.get('SP0', 100)), float(os.environ.get('SP1', 170))); an = np.radians(rng.uniform(-40, 40))
    v0 = (float(sp*np.cos(an)), float(sp*np.sin(an)))
    d = np.array([np.cos(an), np.sin(an)]); nrm = np.array([-d[1], d[0]])
    pm = np.array(ship) + d*rng.uniform(300, 560) + nrm*rng.uniform(-200, 200)
    if not (110 < pm[0] < W-110 and 110 < pm[1] < H-110): return None
    back = np.arctan2(*(pm-np.array(ship))[::-1]); ga = back + np.radians(rng.uniform(-100, 100)); dg = rng.uniform(150, 330); gp = pm + dg*np.array([np.cos(ga), np.sin(ga)])   # 건 = 행성 뒤쪽 멀리(길이 몸체를 스치지 않게)
    if not (40 < gp[0] < W-40 and 40 < gp[1] < H-40) or np.hypot(*(gp-np.array(ship))) < 120: return None
    tu = dict(p=(float(gp[0]), float(gp[1])), kind='gun', aim=float(np.degrees(ga+np.pi)), reach=float(dg-BP),
              period=PER, phase=float(rng.integers(0, PER))/60, target=0, up=True)
    fuel = float(rng.choice([float(x) for x in os.environ.get('FUELS', '0.5,0.6,0.75,0.9').split(',')]))
    lay = dict(ship=ship, v0=v0, wb=(0, 0, W, H), fuel=fuel, turret=[tu], planets=[])
    return lay, dict(p=(float(pm[0]), float(pm[1])), cls=1)


def with_el(lay, el): return dict(lay, planets=[dict(el)] + list(lay['planets']))
def tu_item(lay, it): return dict(lay, turret=[dict(t, item=it) for t in lay['turret']])
def no_el(lay): return dict(lay, turret=[])


def grid3(F, As=range(0, 91, 6), Nst=3):
    Ns = list(range(2, F+1, Nst))
    AA = np.array([a for a in As for n in Ns]); NN = np.array([n for a in As for n in Ns]); return AA, NN


def cellsL(lay, AA, NN, Ls=LS, maxf=900, **kw):
    out = []
    for L in Ls:
        d, _ = cells(lay, AA, NN, L=int(L), maxf=int(L)+maxf, **kw); out.append(d)
    return np.stack(out)


def score(lay, el):
    F = int(round(lay['fuel']*60)); FB = int(round(F*1.5))
    AA, NN = grid3(F); AB, NB = grid3(FB, As=range(0, 121, 3), Nst=1)
    L2 = with_el(lay, el)
    on = cellsL(L2, AA, NN)
    bad = np.zeros((NX, NY), bool)
    nt = dict(L2, turret=[])   # 건 끔 = 포대 몸체도 없이(몸체가 막아 주는 '가짜 강화 필요'를 거름, 첫 후보에서 발견)
    for l2, kw in ((nt, {}), (nt, dict(ship_items=('fuel_boost',))),
                   (no_el(lay), dict(ship_items=('fuel_boost',)))):
        d = cellsL(l2, AB, NB, Ls=[0], **kw); bad |= d.any((0, 1))   # 건 끔·요소 없음은 L과 무관
    sc_on = on[:, 1:]; c_on = sc_on.sum((0, 1)); idle = on[:, 0].any(0)
    tap = sc_on[:, NN <= 0.3*F].sum((0, 1)); hold = sc_on[:, NN >= F-2].sum((0, 1))
    lcov = sc_on.any(1).mean(0)
    nA = len(set(AA.tolist())); cnt = sc_on.reshape(sc_on.shape[0], nA, -1, NX, NY).sum(2)   # (L, A)마다 이기는 N 칸 수(3f 간격)
    wid = cnt.sum((0, 1)) / np.maximum((cnt > 0).sum((0, 1)), 1)   # 바늘 거르기: 평균 ≥ 3칸(≈ 9f)
    X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')
    far = (X > 60) & (X < W-60) & (Y > 60) & (Y < H-60) & (np.hypot(X-lay['ship'][0], Y-lay['ship'][1]) > 380)
    far &= np.hypot(X-el['p'][0], Y-el['p'][1]) > 110
    far &= np.hypot(X-lay['turret'][0]['p'][0], Y-lay['turret'][0]['p'][1]) > 90
    good = (~bad) & (~idle) & far & (tap <= 0.1*c_on) & (hold <= 0.15*c_on) & (c_on >= 30) & (lcov >= 0.25) & (lcov <= 0.75) & (wid >= float(os.environ.get("WID", 2)))
    sc = np.where(good, c_on*np.minimum(wid, 4), 0)
    i = np.unravel_index(np.argmax(sc), sc.shape)
    return int(sc[i]), ((i[0]+.5)*C, (i[1]+.5)*C), float(lcov[i]) + 10*round(float(wid[i]), 1)


def m2(seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        r = rand_m2(rng)
        if r is None: continue
        lay, el = r; k += 1
        s, g, lc = score(lay, el)
        if s >= 30:
            print('HIT', s, 'lcov %.2f wid %.1f' % (lc % 10, lc // 10 / 1), json.dumps(dict(lay=lay, el=el, G=g)), flush=True)
    print('tried', k)


def mind(lay, tab, Ls, As, Ns, maxf=900):
    """WIN run이 포대 중심에 가장 가까이 간 거리의 아래 10%(몸체 스침 거르기)."""
    p = lay['turret'][0]['p']; md = []
    for li in range(0, len(Ls), 3):
        ai, ni = np.where(tab[li])
        if not len(ai): continue
        L = int(Ls[li]); o = sim33.run(lay, L+As[ai], L+As[ai]+Ns[ni], L=L, maxf=L+maxf, trace=True)
        xs = np.array([q[0] for q in o['tr']]); ys = np.array([q[1] for q in o['tr']])
        for e in np.where(o['res'] == 1)[0]:
            n = o['fr'][e]-L; md.append(float(np.hypot(xs[:n, e]-p[0], ys[:n, e]-p[1]).min()))
    return float(np.percentile(md, 10)) if md else 0.0   # 아래 10% 거리


def ev2(lay, el, G, quiet=False, maxf=1100, Lst=5):
    """정밀: L 0..PER(Lst) × A 0..120(3) × N 1..F."""
    F = int(round(lay['fuel']*60))
    Ls = np.arange(0, PER, Lst); As = np.arange(0, 121, 3); Ns = np.arange(1, F+1)
    lg = dict(lay, G=G)
    def tabf(l2, **kw):
        t = []; idle = []
        for L in Ls:
            AA, NN = [g.ravel() for g in np.meshgrid(As, Ns, indexing='ij')]
            o = sim33.run(l2, np.r_[0, L+AA], np.r_[0, L+AA+NN], L=int(L), maxf=int(L)+maxf, **kw)
            t.append((o['res'][1:] == 1).reshape(len(As), len(Ns))); idle.append(o['res'][0])
        return np.stack(t), idle
    tab, idle = tabf(with_el(lg, el)); Lw = tab.any((1, 2))
    out = dict(win=int(tab.sum()), idle=sorted(set(int(x) for x in idle)), Lwin='%d/%d' % (Lw.sum(), len(Ls)),
               hold=int(tab[:, :, -1].sum()), tap=int(tab[:, :, :F//3].sum()))
    for it in ('gravity_up', 'gravity_down', 'gravity_off'):
        t, _ = tabf(with_el(lg, dict(el, item=it))); out['ans_' + it] = (int(t.sum()), int(t.any((1, 2)).sum()))
    t, _ = tabf(dict(with_el(lg, el), turret=[])); out['ans_gunoff'] = (int(t.sum()), int(t.any((1, 2)).sum()))   # 포대 몸체도 없이
    out['mind'] = round(mind(with_el(lg, el), tab, Ls, As, Ns), 1)
    out['noel_boost'] = int(tabf(no_el(lg), ship_items=('fuel_boost',))[0].sum())
    print(out)
    if not quiet:
        print('  L win', ''.join('#' if x else '.' for x in Lw))
        for li in range(0, len(Ls), 6):
            if not Lw[li]: continue
            for ai in range(0, len(As), 4):
                ns = Ns[tab[li, ai]]
                if len(ns): print('  L', Ls[li], 'A', As[ai], 'N', ns.min(), '-', ns.max(), len(ns))
    return tab, out


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm2': m2(int(a[1]), float(a[2]))
    if a[0] == 'ev2':
        for line in open(a[1], encoding='utf-8'):
            if not line.startswith('HIT'): continue
            d = json.loads(line[line.index('{'):]); print('==', line[:24].strip(), d['G'])
            ev2(d['lay'], d['el'], tuple(d['G']), quiet=len(a) > 2)
    if a[0] == 'rescore':   # 옛 HIT 줄을 지금 score로 다시
        for fn in a[1:]:
            for line in open(fn, encoding='utf-8'):
                if not line.startswith('HIT'): continue
                d = json.loads(line[line.index('{'):]); s, g, lc = score(d['lay'], d['el'])
                if s >= 30: print('HIT', s, 'lcov %.2f wid %.1f' % (lc % 10, lc // 10 / 1), json.dumps(dict(lay=d['lay'], el=d['el'], G=g)), flush=True)


# ---- m2s: 정적 ×1.5(행성 강화 아이템 = 건이 켜진 동안과 같은 세기)로 이기는 칸을 먼저 찾는다(바늘 없는 띠),
#      ×1.0·요소 없음은 0. 건은 그 뒤 붙임(위상만 L 창을 옮김). 사용: python t128b.py m2s <seed> <초>
def score_s(lay, el):
    F = int(round(lay['fuel']*60)); FB = int(round(F*1.5))
    AA, NN = grid3(F, As=range(0, 61, 6), Nst=2); AB, NB = grid3(FB, As=range(0, 121, 3), Nst=1)
    nt = dict(lay, turret=[])
    on = cellsL(with_el(nt, dict(el, item='gravity_up')), AA, NN, Ls=[0])[0]
    bad = np.zeros((NX, NY), bool)
    for l2, kw in ((with_el(nt, el), {}), (with_el(nt, el), dict(ship_items=('fuel_boost',))), (nt, dict(ship_items=('fuel_boost',)))):
        bad |= cellsL(l2, AB, NB, Ls=[0], **kw)[0].any(0)
    sc_on = on[1:]; idle = on[0]
    nA = len(set(AA.tolist())); cnt = sc_on.reshape(nA, -1, NX, NY).sum(1)
    c_on = cnt.sum(0); wid = c_on / np.maximum((cnt > 0).sum(0), 1)
    tap = sc_on[NN <= 0.3*F].sum(0); hold = sc_on[NN >= F-2].sum(0)
    X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')
    far = (X > 60) & (X < W-60) & (Y > 60) & (Y < H-60) & (np.hypot(X-lay['ship'][0], Y-lay['ship'][1]) > 380)
    far &= np.hypot(X-el['p'][0], Y-el['p'][1]) > 110
    # 건이 있으면 박자 따라 방치·톡이 이길 수 있다(첫 m2s 후보 전부 idle WIN) → 건 켬 방치(L 5 간격)·톡(N ≤ F/3) 길이 지난 칸은 버림
    L2 = with_el(lay, el); F3 = 4   # 톡(N ≤ 3)·방치만 정확 확인 — 건 박자가 N 띠를 L마다 옮겨 짧은 밀기 WIN은 피할 수 없음
    AT, NT = grid3(F3, As=range(0, 61, 6), Nst=1)
    idle_g = cellsL(L2, np.zeros(1, int), np.zeros(1, int), Ls=np.arange(0, PER, 5)).any((0, 1))   # 건 켬 방치가 지나는 칸(L마다)
    good = (~bad) & (~idle) & (~idle_g) & far & (tap <= 0.1*c_on) & (hold <= 0.15*c_on) & (c_on >= 15) & (wid >= float(os.environ.get('WID', 4)))
    sc = np.where(good, c_on*np.minimum(wid, 8), 0)
    order = np.argsort(-sc, axis=None)[:12]
    for flat in order:   # 정확 확인: 건 켬 방치(L 5 간격)·톡이 실제로 이기면 다음 칸
        i = np.unravel_index(flat, sc.shape)
        if sc[i] <= 0: break
        g = ((i[0]+.5)*C, (i[1]+.5)*C); lg = dict(L2, G=g); ok = True
        for L in range(0, PER, 5):
            A = np.r_[0, L+AT]; B = np.r_[0, L+AT+NT] if L % 15 == 0 else np.r_[0]
            o = sim33.run(lg, A[:len(B)], B, L=L, maxf=L+1000)
            if (o['res'] == 1).any(): ok = False; break
        if ok: return int(sc[i]), g, float(wid[i])
    return 0, (0.0, 0.0), 0.0


def m2s(seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        r = rand_m2(rng)
        if r is None: continue
        lay, el = r; k += 1
        s, g, wd = score_s(lay, el)
        if s >= 30:
            print('HIT', s, 'wid %.1f' % wd, json.dumps(dict(lay=lay, el=el, G=g)), flush=True)
    print('tried', k)


if __name__ == '__main__' and sys.argv[1] == 'm2s':
    m2s(int(sys.argv[2]), float(sys.argv[3]))
