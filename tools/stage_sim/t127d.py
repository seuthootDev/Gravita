# T127d Stage 84 탐색(sim32). 사용: python t127d.py m2 <seed> <초>
#  본 맵 2 = 출발 + 마그네타(SGR 박자, 꺾음) + 오렌지 자기장 행성(답, 반대 돌기 — 꺾인 길을 되감음). L 훑기 = shift(SGR 위상).
#  좋은 Goal 칸 = 답 WIN 많고, 요소 없이(마그네타 아이템 전부·연료 ×1.5) 0, 방치 0, 출발 창(L) 25~80%, 톡·꾹 적음.
import sys, time, json, numpy as np
import sim32
from t127a import cells, C, W, H, NX, NY

PER = 300
LS = np.arange(0, PER, 20)
import os
SHORT = os.environ.get('SHORT') == '1'


def rand_m2(rng):
    ship = (float(rng.uniform(70, 220)), float(rng.uniform(150, 500)))
    sp = rng.uniform(100, 160); an = np.radians(rng.uniform(-35, 35))
    v0 = (float(sp*np.cos(an)), float(sp*np.sin(an)))
    d = np.array([np.cos(an), np.sin(an)]); nrm = np.array([-d[1], d[0]])
    s = int(rng.choice([-1, 1]))
    off = rng.uniform(50, 110)*rng.choice([-1, 1])
    mg = np.array(ship) + d*rng.uniform(260, 420) + nrm*off
    mcls = int(rng.choice([0, 1]))
    if not (120 < mg[0] < W-120 and 110 < mg[1] < H-110): return None
    # 오렌지 자기장 행성: 마그네타 뒤 쪽 아무 곳(마그네타에서 200~380)
    ang = rng.uniform(0, 2*np.pi); r = rng.uniform(240, 420)
    om = mg + r*np.array([np.cos(ang), np.sin(ang)])
    if not (90 < om[0] < W-90 and 90 < om[1] < H-90): return None
    if np.hypot(*(om-np.array(ship))) < 260: return None
    ocls = int(rng.choice([0, 1]))
    if np.hypot(*(om-mg)) < (40+10*mcls+60) + (40+10*ocls+90) + 6: return None   # C13 자기장 영역 겹침 금지
    fuel = float(rng.choice([0.5, 0.6, 0.8]))
    lay = dict(ship=ship, v0=v0, wb=(0, 0, W, H), fuel=fuel,
               planets=[dict(p=(float(mg[0]), float(mg[1])), cls=mcls, ab='magnetar', spin=s, phase=0.0)])
    el = dict(p=(float(om[0]), float(om[1])), cls=ocls, ab='mag', spin=-s)
    return lay, el


def with_el(lay, el): return dict(lay, planets=list(lay['planets']) + [dict(el)])


def m_item(lay, it):
    ps = [dict(q) for q in lay['planets']]; ps[0]['item'] = it; return dict(lay, planets=ps)


def grid3(fuelF, As=range(0, 91, 6), Nst=3, Ls=LS):
    Ns = list(range(2, fuelF+1, Nst))
    LL = np.array([l for l in Ls for a in As for n in Ns]); AA = np.array([a for l in Ls for a in As for n in Ns])
    NN = np.array([n for l in Ls for a in As for n in Ns]); return LL, AA, NN


def cells_s(lay, LL, AA, NN, maxf=1000, **kw):
    sh = np.r_[0, LL]
    return cells(lay, AA, NN, maxf=maxf, shift=sh, **kw)


def score(lay, el):
    F = int(round(lay['fuel']*60)); FB = int(round(F*1.5))
    LL, AA, NN = grid3(F); LB, AB, NB = grid3(FB, Nst=5, Ls=LS[::3])
    on, _ = cells_s(with_el(lay, el), LL, AA, NN)
    bad = np.zeros((NX, NY), bool)
    for it in (None, 'gravity_up', 'gravity_down', 'gravity_off', 'ability_off'):
        d, _ = cells_s(m_item(lay, it), LB, AB, NB); bad |= d.any(0)
    d, _ = cells_s(lay, LB, AB, NB, ship_items=('fuel_boost',)); bad |= d.any(0)
    sc_on = on[1:]; c_on = sc_on.sum(0); idle = on[0]
    tap = sc_on[NN <= 0.3*F].sum(0); hold = sc_on[NN >= F-2].sum(0)
    lcov = np.stack([sc_on[LL == l].any(0) for l in LS]).mean(0)
    X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')
    far = (X > 60) & (X < W-60) & (Y > 60) & (Y < H-60) & (np.hypot(X-lay['ship'][0], Y-lay['ship'][1]) > 380)
    for q in (lay['planets'][0], el):
        far &= np.hypot(X-q['p'][0], Y-q['p'][1]) > 90
    good = (~bad) & (~idle) & far & (tap <= 0.1*c_on) & (hold <= 0.15*c_on) & (c_on >= 30) & (lcov >= 0.25) & (lcov <= 0.8)
    el_off, _ = cells_s(with_el(lay, dict(el, item='ability_off')), LL, AA, NN)
    good &= el_off[1:].sum(0) <= 0.1*c_on
    if SHORT:
        ab, _ = cells_s(m_item(with_el(lay, el), 'ability_off'), LL, AA, NN)
        good &= ab[1:].sum(0) >= 2*c_on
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


def ev2(lay, el, G, quiet=False, maxf=1300):
    """정밀: L 0..299(5) × A 0..120(3) × N 1..F. 답 · 마그네타 아이템 · 요소 없이."""
    F = int(round(lay['fuel']*60))
    Ls = np.arange(0, PER, 5); As = np.arange(0, 121, 3); Ns = np.arange(1, F+1)
    LL, AA, NN = [g.ravel() for g in np.meshgrid(Ls, As, Ns, indexing='ij')]
    lg = dict(lay, G=G)
    run = lambda l, **kw: sim32.run(l, np.r_[0, AA], np.r_[0, AA+NN], L=0, maxf=maxf, shift=np.r_[0, LL], **kw)
    o = run(with_el(lg, el)); w = (o['res'][1:] == 1); tab = w.reshape(len(Ls), len(As), len(Ns))
    Lw = tab.any((1, 2))
    out = dict(win=int(w.sum()), idle=int(o['res'][0]), Lwin=int(Lw.sum())*5, hold=int(tab[:, :, -1].sum()),
               tap=int(tab[:, :, :F//3].sum()))
    for it in ('gravity_up', 'gravity_down', 'gravity_off', 'ability_off'):
        t = (run(m_item(with_el(lg, el), it))['res'][1:] == 1).reshape(tab.shape)
        out['ans_' + it] = (int(t.sum()), int(t.any((1, 2)).sum())*5)
    t = (run(with_el(lg, el), ship_items=('fuel_boost',))['res'][1:] == 1); out['ans_boost'] = int(t.sum())
    t = (run(with_el(lg, dict(el, item='ability_off')))['res'][1:] == 1); out['ans_elab_off'] = int(t.sum())
    for it in (None, 'gravity_up', 'gravity_down', 'gravity_off', 'ability_off'):
        out['noel_' + str(it)] = int((run(m_item(lg, it))['res'][1:] == 1).sum())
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
