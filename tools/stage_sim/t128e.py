# T128e Stage 90 본 맵 2 탐색(sim33). 출발 + 보라 블랙홀(bh) + 오렌지 행성 L(답 요소) → 진입 원 칸(오른쪽, x >= 850).
# 사용: python t128e.py m2 <seed> <초>  → HIT 줄 / python t128e.py ev <파일> [n]
#  좋은 칸 = 밀기 WIN 넓고, 요소 없이(연료 ×1.5 포함) 0, 방치 실패(900f) + 방치 궤적 곁 아님, 톡 적음, 블랙홀 약화 ×1.5 이상(지름길).
import sys, time, json, numpy as np
import sim33, t128b
from t127a import C, W, H, NX, NY
cells = t128b.cells; grid3 = t128b.grid3
X_, Y_ = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')


def rand_m2(rng):
    ship = (float(rng.uniform(70, 260)), float(rng.uniform(110, 540)))
    sp = rng.uniform(100, 170); an = np.radians(rng.uniform(-40, 40))
    v0 = (float(sp*np.cos(an)), float(sp*np.sin(an)))
    d = np.array([np.cos(an), np.sin(an)]); nrm = np.array([-d[1], d[0]])
    s = rng.choice([-1, 1])
    bh = np.array(ship) + d*rng.uniform(260, 520) + nrm*s*rng.uniform(60, 200)
    lp = np.array(ship) + d*rng.uniform(300, 700) - nrm*s*rng.uniform(-60, 260)
    for p, m in ((bh, 80), (lp, 110)):
        if not (m < p[0] < W-m and m < p[1] < H-m): return None
    if np.hypot(*(lp-bh)) < 220 or np.hypot(*(lp-np.array(ship))) < 260: return None
    fuel = float(rng.choice([0.5, 0.6, 0.75]))
    lay = dict(ship=ship, v0=v0, wb=(0, 0, W, H), fuel=fuel, bh=[(float(bh[0]), float(bh[1]))], planets=[], turret=[])
    return lay, dict(p=(float(lp[0]), float(lp[1])), cls=2)


def with_el(lay, el): return dict(lay, planets=[dict(el)] + list(lay['planets']))


def score(lay, el):
    F = int(round(lay['fuel']*60)); FB = int(round(F*1.5))
    L2 = with_el(lay, el)
    if sim33.run(L2, [0], [0], L=0, maxf=900)['res'][0] in (0, 1): return 0, None, 0
    AA, NN = grid3(F, As=range(0, 151, 3), Nst=2)
    on = cells(L2, AA, NN)[0]
    AB, NB = grid3(FB, As=range(0, 151, 3), Nst=1)
    bad = cells(lay, AB, NB, ship_items=('fuel_boost',))[0].any(0)
    sc = on[1:]; idle = on[0].copy()
    for _ in range(2):
        d = idle.copy(); d[1:] |= idle[:-1]; d[:-1] |= idle[1:]; d[:, 1:] |= idle[:, :-1]; d[:, :-1] |= idle[:, 1:]; idle = d
    post = sc.sum(0); tap = sc[NN <= 0.3*F].sum(0); hold = sc[NN >= F-1].sum(0)
    dn = cells(dict(L2, bh_item=['gravity_down']), AA, NN)[0][1:].sum(0)
    nA = len(set(AA.tolist())); cnt = sc.reshape(nA, -1, NX, NY).sum(1)
    wid = post / np.maximum((cnt > 0).sum(0), 1)
    far = (X_ > 850) & (X_ < W-50) & (Y_ > 60) & (Y_ < H-60)
    far &= np.hypot(X_-el['p'][0], Y_-el['p'][1]) > 150
    good = (~bad) & (~idle) & far & (tap <= 0.1*post) & (post >= 12) & (wid >= 3) & (dn >= 1.5*post)
    s = np.where(good, post*np.minimum(wid, 8)*np.where(hold <= 0.5*(cnt > 0).sum(0), 1.5, 1.0), 0)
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
    t, idle, Ns = tab(with_el(lg, el))
    out = dict(win=int(t.sum()), idle=idle, hold=int(t[:, -1].sum()), tap=int(t[:, :F//3].sum()))
    out['bh_down'] = int(tab(dict(with_el(lg, el), bh_item=['gravity_down']))[0].sum())
    out['bh_off'] = int(tab(dict(with_el(lg, el), bh_item=['gravity_off']))[0].sum())
    out['L_down'] = int(tab(with_el(lg, dict(el, item='gravity_down')))[0].sum())
    out['L_up'] = int(tab(with_el(lg, dict(el, item='gravity_up')))[0].sum())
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
