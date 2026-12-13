# T128d Stage 89 탐색(sim33). 본 맵 2 = 출발 → 오렌지 반사판(답)에 튕김 → 튕긴 뒤 밀기(렌즈 안) → Goal, 행성 M(지름길 = 약화).
# 사용: python t128d.py m2 <seed> <초>  → HIT 줄 / python t128d.py ev <파일> [n]
#  좋은 Goal 칸 = 튕긴 뒤 밀기 WIN이 넓고, 튕기기 전 밀기 WIN 적음, 반사판 없음(연료 ×1.5 포함) 0, 방치 0, 행성 M 약화 ×2 이상.
import sys, time, json, numpy as np
import sim33, t128b
from t127a import C, W, H, NX, NY
cells = t128b.cells; grid3 = t128b.grid3
X_, Y_ = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')


def bounce_f(lay, maxf=600):
    o = sim33.run(lay, [0], [0], L=0, maxf=maxf, trace=True)
    P = np.array([(t[0][0], t[1][0]) for t in o['tr']]); d = np.diff(P, axis=0)
    n = np.hypot(d[:, 0], d[:, 1]) + 1e-9; c = (d[1:]*d[:-1]).sum(1)/(n[1:]*n[:-1])
    k = np.where(c < 0.85)[0]
    return int(k[0]) + 1 if len(k) else -1, P


def rand_m2(rng):
    ship = (float(rng.uniform(70, 260)), float(rng.uniform(110, 540)))
    sp = rng.uniform(100, 170); an = np.radians(rng.uniform(-45, 45))
    v0 = (float(sp*np.cos(an)), float(sp*np.sin(an)))
    d = np.array([np.cos(an), np.sin(an)]); nrm = np.array([-d[1], d[0]])
    rp = np.array(ship) + d*rng.uniform(260, 520) + nrm*rng.uniform(-30, 30)
    if not (90 < rp[0] < W-90 and 90 < rp[1] < H-90): return None
    ang = float(rng.uniform(-np.pi, np.pi))
    pm = rp + rng.uniform(-260, 260, 2)
    if not (110 < pm[0] < W-110 and 110 < pm[1] < H-110) or np.hypot(*(pm-rp)) < 130 or np.hypot(*(pm-np.array(ship))) < 160: return None
    fuel = float(rng.choice([0.5, 0.6, 0.75]))
    lay = dict(ship=ship, v0=v0, wb=(0, 0, W, H), fuel=fuel, planets=[dict(p=(float(pm[0]), float(pm[1])), cls=1)], turret=[])
    return lay, dict(p=(float(rp[0]), float(rp[1])), ang=round(ang, 2), len=120.0)


def with_el(lay, el): return dict(lay, refl=[dict(el)])
def pl(lay, it): return dict(lay, planets=[dict(p, item=it) for p in lay['planets']])


def score(lay, el):
    F = int(round(lay['fuel']*60)); FB = int(round(F*1.5))
    L2 = with_el(lay, el)
    bf, P = bounce_f(L2)
    if bf < 20 or bf > 110: return 0, None, 0
    AA, NN = grid3(F, As=range(0, 151, 3), Nst=2)
    on = cells(L2, AA, NN)[0]
    AB, NB = grid3(FB, As=range(0, 151, 3), Nst=1)
    bad = cells(lay, AB, NB, ship_items=('fuel_boost',))[0].any(0)
    sc = on[1:]; idle = on[0].copy()
    if sim33.run(L2, [0], [0], L=0, maxf=900)['res'][0] in (0, 1): return 0, None, 0   # 방치는 900f 안에 실패로 끝나야
    for _ in range(2):   # 방치 궤적 곁(±3칸 ≈ 72px)도 Goal 못 둠 — 톡 WIN 막기
        d = idle.copy(); d[1:] |= idle[:-1]; d[:-1] |= idle[1:]; d[:, 1:] |= idle[:, :-1]; d[:, :-1] |= idle[:, 1:]; idle = d
    tap = sc[NN <= 0.3*F].sum(0)
    post = sc[AA >= bf].sum(0); pre = sc[AA < bf].sum(0)
    dn = cells(pl(L2, 'gravity_down'), AA, NN)[0][1:].sum(0)
    nA = len(set(AA[AA >= bf].tolist())); cnt = sc[AA >= bf].reshape(nA, -1, NX, NY).sum(1)
    wid = post / np.maximum((cnt > 0).sum(0), 1)
    far = (X_ > 60) & (X_ < W-60) & (Y_ > 60) & (Y_ < H-60) & (np.hypot(X_-lay['ship'][0], Y_-lay['ship'][1]) > 380)
    far &= np.hypot(X_-el['p'][0], Y_-el['p'][1]) > 140
    good = (~bad) & (~idle) & far & (pre <= 0.1*post) & (tap <= 0.1*post) & (post >= 12) & (wid >= 3) & (dn >= 2*post)
    s = np.where(good, post*np.minimum(wid, 8), 0)
    i = np.unravel_index(np.argmax(s), s.shape)
    return int(s[i]), ((i[0]+.5)*C, (i[1]+.5)*C), float(wid[i])


def m2(seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        r = rand_m2(rng)
        if r is None: continue
        lay, el = r; k += 1
        s, g, wd = score(lay, el)
        if s >= 30:
            print('HIT', s, 'wid %.1f' % wd, json.dumps(dict(lay=lay, el=el, G=g)), flush=True)
    print('tried', k)


def tab(lay, As=range(0, 151, 3), L=0, maxf=1100, Nmax=None, **kw):
    F = Nmax or int(round(lay['fuel']*60)); Ns = np.arange(1, F+1)
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), Ns, indexing='ij')]
    o = sim33.run(lay, np.r_[0, L+AA], np.r_[0, L+AA+NN], L=L, maxf=L+maxf, **kw)
    return (o['res'][1:] == 1).reshape(len(As), len(Ns)), int(o['res'][0]), Ns


def ev(lay, el, G):
    lg = dict(lay, G=G); F = int(round(lay['fuel']*60))
    t, idle, Ns = tab(with_el(lg, el)); bf, _ = bounce_f(with_el(lg, el))
    out = dict(win=int(t.sum()), idle=idle, bounce=bf, hold=int(t[:, -1].sum()), tap=int(t[:, :F//3].sum()))
    for it in ('gravity_up', 'gravity_down', 'gravity_off'):
        out[it] = int(tab(pl(with_el(lg, el), it))[0].sum())
    out['refl_off'] = int(tab(with_el(lg, dict(el, item='ability_off')))[0].sum())
    out['noel_boost'] = int(tab(lg, Nmax=int(F*1.5), ship_items=('fuel_boost',))[0].sum())
    print(out)
    As = np.arange(0, 151, 3)
    for ai in range(0, len(As), 3):
        ns = Ns[t[ai]]
        if len(ns): print('  A', As[ai], 'N', ns.min(), '-', ns.max(), len(ns))
    return t


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm2': m2(int(a[1]), float(a[2]))
    if a[0] == 'ev':
        n = int(a[2]) if len(a) > 2 else 99
        for line in open(a[1], encoding='utf-8'):
            if not line.startswith('HIT') or n <= 0: continue
            n -= 1; d = json.loads(line[line.index('{'):]); print('==', line[:22].strip(), d['G'], d['el'])
            ev(d['lay'], d['el'], tuple(d['G']))
