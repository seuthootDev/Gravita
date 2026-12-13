# T127c Stage 83 탐색(sim32). 사용: python t127c.py m2 <seed> <초>
#  본 맵 2 = 출발 + 은하수 길 + 행성 M + 오렌지 바람 띠(답). 좋은 Goal 칸 = 띠 켬 WIN 많고, 띠 없이(연료 ×1.5, 행성 M 강화/약화/제거) 0, 방치 0.
import sys, time, json, numpy as np
import sim32
from t127a import cells, C, W, H, NX, NY
from t127b import grid


def rand_m2(rng):
    ship = (float(rng.uniform(70, 200)), float(rng.uniform(150, 500)))
    sp = rng.uniform(100, 150); an = np.radians(rng.uniform(-30, 30))
    v0 = (float(sp*np.cos(an)), float(sp*np.sin(an)))
    e = np.array(ship) + np.array([np.cos(an), np.sin(an)])*rng.uniform(45, 90)
    a1 = an + np.radians(rng.uniform(-60, 60)); p1 = e + np.array([np.cos(a1), np.sin(a1)])*rng.uniform(80, 120)
    a2 = a1 + np.radians(rng.uniform(-70, 70)); p2 = p1 + np.array([np.cos(a2), np.sin(a2)])*rng.uniform(80, 120)
    pts = [tuple(map(float, np.round(q, 1))) for q in (e, p1, p2)]
    if not all(60 < q[0] < W-60 and 60 < q[1] < H-60 for q in pts): return None
    ex = np.array(pts[-1]); ed = np.array([np.cos(a2), np.sin(a2)])
    wa = a2 + np.radians(rng.uniform(-110, 110))
    wc = ex + ed*rng.uniform(90, 170) + np.array([-ed[1], ed[0]])*rng.uniform(-40, 40)
    wsz = (float(rng.choice([240, 280, 320])), float(rng.choice([110, 130])))
    if not (100 < wc[0] < W-100 and 100 < wc[1] < H-100): return None
    pm = (float(rng.uniform(380, 1050)), float(rng.uniform(100, 550)))
    if np.hypot(*(np.array(pm)-ex)) < 140 or np.hypot(*(np.array(pm)-wc)) < 150 or min(np.hypot(*(np.array(pm)-np.array(q))) for q in pts) < 110:
        return None
    fuel = float(rng.choice([0.6, 0.8, 1.0]))
    lay = dict(ship=ship, v0=v0, wb=(0, 0, W, H), fuel=fuel, rail=[dict(pts=pts)], planets=[dict(p=pm, cls=1)])
    wind = dict(p=(float(wc[0]), float(wc[1])), size=wsz, ang=float(np.degrees(wa)))
    return lay, wind


def pm_item(lay, it):
    ps = [dict(q) for q in lay['planets']]; ps[0]['item'] = it; return dict(lay, planets=ps)


def score(lay, wind):
    fuelF = int(round(lay['fuel']*60)); fb = int(round(fuelF*1.5))
    AA, NN = grid(fuelF, As=range(0, 211, 5)); AB, NB = grid(fb, As=range(0, 211, 5), Nst=3)
    on, _ = cells(dict(lay, wind=[wind]), AA, NN, maxf=1100)
    bad = np.zeros((NX, NY), bool)
    for it in (None, 'gravity_up', 'gravity_down', 'gravity_off'):
        d, _ = cells(pm_item(lay, it), AB, NB, maxf=1100); bad |= d.any(0)
    dn, _ = cells(pm_item(dict(lay, wind=[wind]), 'gravity_down'), AA, NN, maxf=1100)
    c_on = on[1:].sum(0); idle = on[0]; c_dn = dn[1:].sum(0)
    tap = on[1:][NN <= 0.35*fuelF].sum(0); hold = on[1:][NN >= fuelF-3].sum(0)
    X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')
    p = lay['planets'][0]['p']; s = lay['ship']; wc = wind['p']
    far = (X > 60) & (X < W-60) & (Y > 60) & (Y < H-60) & (np.hypot(X-p[0], Y-p[1]) > 90) & \
          (np.hypot(X-s[0], Y-s[1]) > 400) & (np.hypot(X-wc[0], Y-wc[1]) > 120)
    uA = np.unique(AA); cov = np.stack([on[1:][AA == a].any(0) for a in uA]).mean(0)
    good = (~bad) & (~idle) & (~dn[0]) & far & (tap <= 0.05*c_on) & (hold <= 0.1*c_on) & (c_on >= 40) & \
           (cov >= 0.12) & ~on[1:][AA <= 20].any(0)
    sc = np.where(good, np.minimum(c_on, 0.3*len(AA)), 0)
    i = np.unravel_index(np.argmax(sc), sc.shape)
    print('  cov %.2f' % cov[i] if sc[i] else '', end='')
    return int(c_on[i]) if sc[i] else 0, ((i[0]+.5)*C, (i[1]+.5)*C), len(AA), int(c_dn[i])


def m2(seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        r = rand_m2(rng)
        if r is None: continue
        lay, wind = r; k += 1
        s, g, n, dn = score(lay, wind)
        if s >= 30:
            print('HIT', s, n, 'dn', dn, json.dumps(dict(lay=lay, wind=wind, G=g)), flush=True)
    print('tried', k)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm2': m2(int(a[1]), float(a[2]))


def ev2(lay, wind, G, Amax=200, maxf=1300, quiet=False):
    """정밀: A 0..Amax(2) × N 1..fuelF. 띠 켬 WIN · 아이템별 · 띠 없이(×1.5)."""
    fuelF = int(round(lay['fuel']*60))
    As = np.arange(0, Amax+1, 2); Ns = np.arange(1, int(fuelF*1.5)+1)
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    lg = dict(lay, G=G); inF = NN <= fuelF
    run = lambda l, **kw: sim32.run(l, np.r_[0, AA], np.r_[0, AA+NN], L=0, maxf=maxf, **kw)
    on = run(dict(lg, wind=[wind])); w = (on['res'][1:] == 1) & inF; tab = w.reshape(len(As), len(Ns))
    used = (NN/fuelF)[w]
    out = dict(win=int(w.sum()), idle=int(on['res'][0]), A0=int(tab[0].sum()), hold=int(tab[:, fuelF-1].sum()),
               tap=int(tab[:, :int(.35*fuelF)].sum()), f7095=int(((used >= .7) & (used <= .95)).sum()))
    for it in ('gravity_up', 'gravity_down', 'gravity_off'):
        out['band_' + it] = int(((run(pm_item(dict(lg, wind=[wind]), it))['res'][1:] == 1) & inF).sum())
    out['band_ab_off'] = int(((run(dict(lg, wind=[dict(wind, item='ability_off')]))['res'][1:] == 1)).sum())
    for it in (None, 'gravity_up', 'gravity_down', 'gravity_off'):
        out['noband_' + str(it)] = int((run(pm_item(lg, it))['res'][1:] == 1).sum())
    out['noband_boost'] = int((run(lg, ship_items=('fuel_boost',))['res'][1:] == 1).sum())
    print(out)
    if not quiet:
        rows = [(a, Ns[tab[i]]) for i, a in enumerate(As) if tab[i].any()]
        for a, ns in rows[::max(1, len(rows)//16)]:
            print('  A', a, 'N', ns.min(), '-', ns.max(), 'cnt', len(ns))
    return tab, out


if __name__ == '__main__' and sys.argv[1] == 'ev2':
    for line in open(sys.argv[2], encoding='utf-8'):
        if not line.startswith('HIT'): continue
        d = json.loads(line[line.index('{'):]); print('==', line[:30].strip(), d['lay']['planets'][0]['p'], d['G'])
        ev2(d['lay'], d['wind'], tuple(d['G']), quiet=len(sys.argv) > 3)
