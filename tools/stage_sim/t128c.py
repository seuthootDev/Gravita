# T128c Stage 88 탐색(sim33). 본 맵 2 = 출발 + 오렌지 자기장 행성(답, ab 'mag') → Goal. 설치탄 폭풍은 뒤에 붙임(빼기만 함).
# 사용: python t128c.py m2 <seed> <초>  → HIT 줄 / python t128c.py ev <파일> [n]
#  좋은 Goal 칸 = 자기장 켬 WIN 띠가 넓고, 자기장 끔(행성 중력만)·요소 없음(연료 ×1.5 포함) 0, 방치 0, 톡·꾹 적음.
import sys, time, json, os, numpy as np
import sim33, t128b
from t127a import C, W, H, NX, NY
cells = t128b.cells; grid3 = t128b.grid3


def rand_m2(rng):
    ship = (float(rng.uniform(70, 260)), float(rng.uniform(110, 540)))
    sp = rng.uniform(100, 170); an = np.radians(rng.uniform(-45, 45))
    v0 = (float(sp*np.cos(an)), float(sp*np.sin(an)))
    d = np.array([np.cos(an), np.sin(an)]); nrm = np.array([-d[1], d[0]])
    pm = np.array(ship) + d*rng.uniform(250, 560) + nrm*rng.uniform(-180, 180)
    if not (110 < pm[0] < W-110 and 110 < pm[1] < H-110): return None
    fuel = float(rng.choice([0.5, 0.6, 0.75, 0.9]))
    lay = dict(ship=ship, v0=v0, wb=(0, 0, W, H), fuel=fuel, planets=[], turret=[])
    return lay, dict(p=(float(pm[0]), float(pm[1])), cls=int(rng.choice([0, 1])), ab='mag', spin=int(rng.choice([-1, 1])))


def with_el(lay, el): return dict(lay, planets=[dict(el)] + list(lay['planets']))


def score(lay, el):
    F = int(round(lay['fuel']*60)); FB = int(round(F*1.5))
    AA, NN = grid3(F, As=range(0, 61, 4), Nst=2); AB, NB = grid3(FB, As=range(0, 121, 3), Nst=1)
    on = cells(with_el(lay, el), AA, NN)[0]
    bad = np.zeros((NX, NY), bool)
    off = with_el(lay, dict(el, item='ability_off'))
    for l2, kw in ((off, {}), (off, dict(ship_items=('fuel_boost',))), (lay, dict(ship_items=('fuel_boost',)))):
        bad |= cells(l2, AB, NB, **kw)[0].any(0)
    sc_on = on[1:]; idle = on[0]
    nA = len(set(AA.tolist())); cnt = sc_on.reshape(nA, -1, NX, NY).sum(1)
    c_on = cnt.sum(0); wid = c_on / np.maximum((cnt > 0).sum(0), 1); acov = (cnt > 0).mean(0)
    tap = sc_on[NN <= 0.3*F].sum(0); hold = sc_on[NN >= 0.8*F].sum(0)
    X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')
    far = (X > 60) & (X < W-60) & (Y > 60) & (Y < H-60) & (np.hypot(X-lay['ship'][0], Y-lay['ship'][1]) > 380)
    far &= np.hypot(X-el['p'][0], Y-el['p'][1]) > 120
    good = (~bad) & (~idle) & far & (tap <= 0.1*c_on) & (hold <= 0.03*c_on) & (c_on >= 15) & (wid >= 4) & (acov >= 0.3)
    sc = np.where(good, c_on*np.minimum(wid, 8), 0)
    i = np.unravel_index(np.argmax(sc), sc.shape)
    return int(sc[i]), ((i[0]+.5)*C, (i[1]+.5)*C), float(wid[i])


def m2(seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        r = rand_m2(rng)
        if r is None: continue
        lay, el = r; k += 1
        s, g, wd = score(lay, el)
        if s >= 40:
            print('HIT', s, 'wid %.1f' % wd, json.dumps(dict(lay=lay, el=el, G=g)), flush=True)
    print('tried', k)


def tab(lay, As=range(0, 121, 3), L=0, maxf=1100, Nmax=None, **kw):
    F = Nmax or int(round(lay['fuel']*60)); Ns = np.arange(1, F+1)
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), Ns, indexing='ij')]
    o = sim33.run(lay, np.r_[0, L+AA], np.r_[0, L+AA+NN], L=L, maxf=L+maxf, **kw)
    return (o['res'][1:] == 1).reshape(len(As), len(Ns)), int(o['res'][0]), Ns


def ev(lay, el, G):
    lg = dict(lay, G=G); F = int(round(lay['fuel']*60))
    t, idle, Ns = tab(with_el(lg, el))
    out = dict(win=int(t.sum()), idle=idle, hold=int(t[:, -1].sum()), tap=int(t[:, :F//3].sum()))
    for it in ('gravity_up', 'gravity_down', 'gravity_off', 'ability_off'):
        out[it] = int(tab(with_el(lg, dict(el, item=it)))[0].sum())
    out['noel_boost'] = int(tab(lg, Nmax=int(F*1.5), ship_items=('fuel_boost',))[0].sum())
    print(out)
    As = np.arange(0, 121, 3)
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
