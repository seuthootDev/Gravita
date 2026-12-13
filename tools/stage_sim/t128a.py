# T128a Stage 86 탐색(sim33). 사용: python t128a.py m2 <seed> <초> | ev2 <파일> [q]
#  본 맵 2 = 출발 + 빙결 포대(출발 직선을 가로지름, 주기 240) + 오렌지 행성 S와 그 달(답 = 요소 둘, 달 주기 240). L 훑기 = 실제 출발 L(포대 위상).
#  좋은 Goal 칸 = 답 WIN 많고, 요소 없이(포대 무효·연료 ×1.5·보호막) 0, 방치 0, 출발 창(L) 25~80%, 톡·꾹 적음.
import sys, time, json, numpy as np
import sim33
import t127a
from t127a import C, W, H, NX, NY
t127a.sim32 = sim33          # cells()가 sim33을 쓰게
cells = t127a.cells
PER = 240
LS = np.arange(0, PER, 20)


def rand_m2(rng):
    ship = (float(rng.uniform(70, 220)), float(rng.uniform(150, 500)))
    sp = rng.uniform(100, 160); an = np.radians(rng.uniform(-35, 35))
    v0 = (float(sp*np.cos(an)), float(sp*np.sin(an)))
    d = np.array([np.cos(an), np.sin(an)]); nrm = np.array([-d[1], d[0]])
    cross = np.array(ship) + d*rng.uniform(70, 220)
    side = rng.choice([-1, 1]); off = rng.uniform(110, 220)
    tp = cross + nrm*side*off
    if not (40 < tp[0] < W-40 and 40 < tp[1] < H-40): return None
    aim = float(np.degrees(np.arctan2(*(cross-tp)[::-1])))
    tu = dict(p=(float(tp[0]), float(tp[1])), kind='freeze', aim=aim, reach=float(off+70), period=PER, phase=0.0)
    ps = np.array(ship) + d*rng.uniform(280, 520) + nrm*rng.uniform(-170, 170)
    if not (110 < ps[0] < W-110 and 110 < ps[1] < H-110): return None
    if np.hypot(*(ps-tp)) < 160: return None
    fuel = float(rng.choice([0.5, 0.6, 0.8]))
    lay = dict(ship=ship, v0=v0, wb=(0, 0, W, H), fuel=fuel, turret=[tu], planets=[])
    pp = (float(ps[0]), float(ps[1]))
    mo = dict(c=pp, cls=int(rng.choice([0, 1])), R=float(rng.uniform(85, 150)), w=float(rng.choice([-1, 1])*2*np.pi/(PER/60)),
              ph=float(rng.uniform(0, 2*np.pi)))
    return lay, dict(p=pp, cls=0, moon=mo)


def with_el(lay, el):
    pl = {k: v for k, v in el.items() if k != 'moon'}
    out = dict(lay, planets=list(lay['planets']) + [pl])
    if el.get('moon'): out['moons'] = list(lay.get('moons', [])) + [dict(el['moon'])]
    return out
def tu_item(lay, it): return dict(lay, turret=[dict(t, item=it) for t in lay['turret']])


def grid3(F, As=range(0, 91, 6), Nst=3):
    Ns = list(range(2, F+1, Nst))
    AA = np.array([a for a in As for n in Ns]); NN = np.array([n for a in As for n in Ns]); return AA, NN


def cellsL(lay, AA, NN, Ls=LS, maxf=900, **kw):
    out = []
    for L in Ls:
        d, _ = cells(lay, AA, NN, L=int(L), maxf=int(L)+maxf, **kw); out.append(d)
    return np.stack(out)   # [nL, 1+n, NX, NY]


def score(lay, el):
    F = int(round(lay['fuel']*60)); FB = int(round(F*1.5))
    AA, NN = grid3(F); AB, NB = grid3(FB, Nst=5)
    on = cellsL(with_el(lay, el), AA, NN)
    bad = np.zeros((NX, NY), bool)
    for l2, kw in ((lay, {}), (tu_item(lay, 'ability_off'), {}), (lay, dict(ship_items=('fuel_boost',)))):
        d = cellsL(l2, AB, NB, Ls=LS[::3], **kw); bad |= d.any((0, 1))
    sc_on = on[:, 1:]; c_on = sc_on.sum((0, 1)); idle = on[:, 0].any(0)
    tap = sc_on[:, NN <= 0.3*F].sum((0, 1)); hold = sc_on[:, NN >= F-2].sum((0, 1))
    lcov = sc_on.any(1).mean(0)   # 이기는 출발 L 비율(달 위상 + 빙결) = 판단 ③
    X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')
    far = (X > 60) & (X < W-60) & (Y > 60) & (Y < H-60) & (np.hypot(X-lay['ship'][0], Y-lay['ship'][1]) > 380)
    far &= np.abs(np.hypot(X-el['p'][0], Y-el['p'][1]) - el['moon']['R']) > 50
    far &= np.hypot(X-el['p'][0], Y-el['p'][1]) > 90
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


def ev2(lay, el, G, quiet=False, maxf=1100, Lst=4):
    """정밀: L 0..239(Lst) × A 0..120(3) × N 1..F."""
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
    t, _ = tabf(tu_item(with_el(lg, el), 'ability_off')); out['ans_tuoff'] = (int(t.sum()), int(t.any((1, 2)).sum()))
    for nm, l2, kw in (('noel', lg, {}), ('noel_tuoff', tu_item(lg, 'ability_off'), {}), ('noel_boost', lg, dict(ship_items=('fuel_boost',)))):
        out[nm] = int(tabf(l2, **kw)[0].sum())
    print(out)
    if not quiet:
        print('  L win', ''.join('#' if x else '.' for x in Lw))
        for li in range(0, len(Ls), 5):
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
