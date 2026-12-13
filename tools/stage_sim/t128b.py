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
    sp = rng.uniform(100, 170); an = np.radians(rng.uniform(-40, 40))
    v0 = (float(sp*np.cos(an)), float(sp*np.sin(an)))
    d = np.array([np.cos(an), np.sin(an)]); nrm = np.array([-d[1], d[0]])
    pm = np.array(ship) + d*rng.uniform(300, 560) + nrm*rng.uniform(-200, 200)
    if not (110 < pm[0] < W-110 and 110 < pm[1] < H-110): return None
    ga = rng.uniform(0, 2*np.pi); dg = rng.uniform(120, 230); gp = pm + dg*np.array([np.cos(ga), np.sin(ga)])
    if not (40 < gp[0] < W-40 and 40 < gp[1] < H-40) or np.hypot(*(gp-np.array(ship))) < 120: return None
    tu = dict(p=(float(gp[0]), float(gp[1])), kind='gun', aim=float(np.degrees(ga+np.pi)), reach=float(dg-BP),
              period=PER, phase=float(rng.integers(0, PER))/60, target=0, up=True)
    fuel = float(rng.choice([0.5, 0.6, 0.75, 0.9]))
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
    for l2, kw in ((tu_item(L2, 'ability_off'), {}), (tu_item(L2, 'ability_off'), dict(ship_items=('fuel_boost',))),
                   (no_el(lay), dict(ship_items=('fuel_boost',)))):
        d = cellsL(l2, AB, NB, Ls=[0], **kw); bad |= d.any((0, 1))   # 건 끔·요소 없음은 L과 무관
    sc_on = on[:, 1:]; c_on = sc_on.sum((0, 1)); idle = on[:, 0].any(0)
    tap = sc_on[:, NN <= 0.3*F].sum((0, 1)); hold = sc_on[:, NN >= F-2].sum((0, 1))
    lcov = sc_on.any(1).mean(0)
    X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')
    far = (X > 60) & (X < W-60) & (Y > 60) & (Y < H-60) & (np.hypot(X-lay['ship'][0], Y-lay['ship'][1]) > 380)
    far &= np.hypot(X-el['p'][0], Y-el['p'][1]) > 110
    far &= np.hypot(X-lay['turret'][0]['p'][0], Y-lay['turret'][0]['p'][1]) > 90
    good = (~bad) & (~idle) & far & (tap <= 0.1*c_on) & (hold <= 0.15*c_on) & (c_on >= 30) & (lcov >= 0.25) & (lcov <= 0.75)
    sc = np.where(good, c_on, 0)
    i = np.unravel_index(np.argmax(sc), sc.shape)
    return int(sc[i]), ((i[0]+.5)*C, (i[1]+.5)*C), float(lcov[i])


def m2(seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        r = rand_m2(rng)
        if r is None: continue
        lay, el = r; k += 1
        s, g, lc = score(lay, el)
        if s >= 30:
            print('HIT', s, 'lcov %.2f' % lc, json.dumps(dict(lay=lay, el=el, G=g)), flush=True)
    print('tried', k)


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
    t, _ = tabf(tu_item(with_el(lg, el), 'ability_off')); out['ans_gunoff'] = (int(t.sum()), int(t.any((1, 2)).sum()))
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
                if s >= 30: print('HIT', s, 'lcov %.2f' % lc, json.dumps(dict(lay=d['lay'], el=d['el'], G=g)), flush=True)
