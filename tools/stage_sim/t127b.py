# T127b Stage 82 탐색(sim32). 사용: python t127b.py m2 <seed> <초>
#  본 맵 2 = 출발 + 보라 블랙홀 + 오렌지 행성 M(답). 좋은 Goal 칸 = 행성 M 켬 WIN 많고, 행성 M 없이(연료 ×1.5, 블랙홀 강화/약화/제거) 0, 방치 0.
import sys, time, json, numpy as np
import sim32
from t127a import cells, C, W, H, NX, NY


def grid(fuelF, As=range(0, 151, 3), Nst=2):
    Ns = list(range(2, fuelF + 1, Nst))
    AA = np.array([a for a in As for n in Ns]); NN = np.array([n for a in As for n in Ns])
    return AA, NN


def rand_m2(rng):
    ship = (float(rng.uniform(80, 220)), float(rng.uniform(150, 500)))
    sp = rng.uniform(90, 160); an = np.radians(rng.uniform(-30, 30))
    v0 = (float(sp*np.cos(an)), float(sp*np.sin(an)))
    bh = (float(rng.uniform(420, 760)), float(rng.uniform(140, 510)))
    pm = (float(rng.uniform(420, 1000)), float(rng.uniform(100, 550)))
    d = np.hypot(pm[0]-bh[0], pm[1]-bh[1])
    if d < 170 or d > 380 or np.hypot(bh[0]-ship[0], bh[1]-ship[1]) < 250: return None
    fuel = float(rng.choice([0.7, 0.85, 1.0]))
    return dict(ship=ship, v0=v0, wb=(0, 0, W, H), fuel=fuel, bh=[bh]), dict(p=pm, cls=1)


def score(lay, pm):
    fuelF = int(round(lay['fuel']*60)); fb = int(round(fuelF*1.5))
    AA, NN = grid(fuelF); AB, NB = grid(fb, Nst=3)
    on, _ = cells(dict(lay, planets=[pm]), AA, NN, maxf=1100)
    bad = np.zeros((NX, NY), bool)
    for it in (None, 'gravity_up', 'gravity_down', 'gravity_off'):
        d, _ = cells(dict(lay, bh_item=[it]), AB, NB, maxf=1100); bad |= d.any(0)
    nobh, _ = cells(dict(lay, planets=[pm], bh_item=['gravity_off']), AA, NN)
    c_on = on[1:].sum(0); idle = on[0]; c_nobh = nobh[1:].sum(0)
    a0 = on[1:][AA == 0].sum(0)
    tap = on[1:][NN <= 0.35*fuelF].sum(0); hold = on[1:][NN >= fuelF-3].sum(0)
    X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')
    bh = lay['bh'][0]; p = pm['p']
    far = (X > 60) & (X < W-60) & (Y > 60) & (Y < H-60) & (np.hypot(X-bh[0], Y-bh[1]) > 110) & \
          (np.hypot(X-p[0], Y-p[1]) > 100) & (np.hypot(X-lay['ship'][0], Y-lay['ship'][1]) > 350)
    good = (~bad) & (~idle) & far & (c_nobh <= 0.3*c_on) & (a0 <= 0.2*c_on) & (tap <= 0.03*c_on) & (hold <= 0.05*c_on)
    sc = np.where(good, np.minimum(c_on, 0.45*len(AA)), 0)
    i = np.unravel_index(np.argmax(sc), sc.shape)
    return int(sc[i]), ((i[0]+.5)*C, (i[1]+.5)*C), len(AA)


def m2(seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        r = rand_m2(rng)
        if r is None: continue
        lay, pm = r; k += 1
        s, g, n = score(lay, pm)
        if s >= 30:
            print('HIT', s, n, json.dumps(dict(lay=lay, pm=pm, G=g)), flush=True)
    print('tried', k)


def ev2(lay, pm, G, Amax=200, maxf=1200, extra=()):
    """정밀: A 0..Amax × N 1..fuelF. 켬 WIN + 나쁜 설정(요소 없이 ×1.5 · 블랙홀 아이템) WIN."""
    fuelF = int(round(lay['fuel']*60))
    As = np.arange(0, Amax+1, 2); Ns = np.arange(1, int(fuelF*1.5)+1)
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    lg = dict(lay, G=G)
    def cnt(l, **kw):
        o = sim32.run(l, np.r_[0, AA], np.r_[0, AA+NN], L=0, maxf=maxf, **kw); return o
    on = cnt(dict(lg, planets=[pm] + list(extra)))
    w = (on['res'][1:] == 1) & (NN <= fuelF); tab = w.reshape(len(As), len(Ns))
    used = (NN/fuelF)[w]
    print('WIN', w.sum(), 'idle', sim32.CODE.get(int(on['res'][0]), int(on['res'][0])) if hasattr(sim32, 'CODE') else int(on['res'][0]),
          'A0', int(tab[0].sum()), 'hold', int(tab[:, fuelF-1].sum()), 'fuel70-95', int(((used >= .7) & (used <= .95)).sum()))
    for it in (None, 'gravity_up', 'gravity_down', 'gravity_off'):
        o = cnt(dict(lg, planets=list(extra), bh_item=[it])); print('  noPM bh', it, int((o['res'][1:] == 1).sum()))
        o = cnt(dict(lg, planets=[pm] + list(extra), bh_item=[it])); print('  PM   bh', it, int(((o['res'][1:] == 1) & (NN <= fuelF)).sum()))
    rows = [(a, Ns[tab[i]]) for i, a in enumerate(As) if tab[i].any()]
    for a, ns in rows[::max(1, len(rows)//20)]:
        print('  A', a, 'N', ns.min(), '-', ns.max(), 'cnt', len(ns))
    return tab


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'm2': m2(int(a[1]), float(a[2]))
    if a[0] == 'ev2':
        d = json.loads(a[1]); ev2(d['lay'], d['pm'], tuple(d['G']))


# ── Stage 82 확인(배치 = t127b_lay) ──
CODE2 = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 5: 'BH', 6: 'HAZARD', 7: 'PULSAR', 15: 'LASER', 16: 'POINT', 17: 'CORE'}


def Y_():
    import importlib, t127b_lay; return importlib.reload(t127b_lay)


def tab2(lay, Ls=(0,), Amax=200, Ast=1, maxf=1200, fuelF=None, **kw):
    fuelF = fuelF or int(round(lay['fuel']*60*(1.5 if 'fuel_boost' in kw.get('ship_items', ()) else 1)))
    As = np.arange(0, Amax+1, Ast); Ns = np.arange(1, fuelF+1)
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    tot = np.zeros((len(As), len(Ns)), int)
    for L in Ls:
        o = sim32.run(lay, L+AA, L+AA+NN, L=L, maxf=maxf, **kw)
        tot += (o['res'] == 1).reshape(len(As), len(Ns))
    return tot, As, Ns


def room_tab():
    """방: 코어 frame c에서 진입. A(진입 뒤 밀기 시작) 0..200 × N 1..탱크 → 포인트 번호(16) / 실패 글자."""
    Y = Y_(); m1 = Y.main1(); TF = int(round(Y.TESS_FUEL*60))
    # 방만 따로: 진입 자리·속도에서 출발(= 엔진 방 진입)
    lay = dict(ship=(-3000.0, 300.0), v0=(1.0, 0.0), wb=Y.WB, fuel=TF/60, planets=[dict(p=Y.gl(Y.ROOM_PM), cls=Y.ROOM_CLS)],
               tess=dict(hole=[(-3000.0, 300.0)], room=dict(p=Y.ROOM_P, size=(1152, 648), entry=Y.ENTRY, vel=Y.EVEL), points=[Y.gl(p) for p in Y.PTS_L]))
    c = int(sim32.run(lay, [0], [0], L=0, maxf=50)['core_f'][0]); print('core_f', c)
    o = sim32.run(lay, [0], [0], L=0, maxf=1200); print('room idle', CODE2[int(o['res'][0])], int(o['pt'][0]), int(o['fr'][0]))
    for A in range(0, 201, 4):
        Ns = np.arange(1, TF+1)
        o = sim32.run(lay, np.full(len(Ns), c+A), c+A+Ns, L=0, maxf=1200)
        print('A%3d' % A, ''.join(str(int(p)) if r == 16 else {4: 'o', 2: 'p', 0: 't'}.get(int(r), '?') for r, p in zip(o['res'], o['pt'])),
              int(o['fr'].max()))


if __name__ == '__main__' and sys.argv[1] == 'room': room_tab()


def ohscan():
    Y = Y_(); out = []
    for x in range(200, 1101, 20):
        for y in range(60, 600, 20):
            p = (float(x), float(y))
            if min(np.hypot(p[0]-q[0], p[1]-q[1]) - r for q, r in [(Y.G, 140), (Y.PMO, 140), (Y.BH, 200), (Y.SHIP, 200)]) < 0: continue
            o = sim32.run(Y.main1(room=False, oh=p), [0], [0], L=0, maxf=600)
            if o['res'][0] == 17: out.append((int(o['core_f'][0]), p))
    out.sort(); print(len(out)); print([o for o in out if o[0] >= 90])


if __name__ == '__main__' and sys.argv[1] == 'oh': ohscan()


def puscan(oh, secs=250, dbg=False):
    Y = Y_(); t0 = time.time()
    lay2 = Y.main2(Y.ANSWER)
    As = np.arange(0, 121, 6); Ns = np.arange(4, 37, 2)
    AA = np.repeat(As, len(Ns)); NN = np.tile(Ns, len(As))
    base_w = int((sim32.run(lay2, AA, AA+NN, L=0, maxf=900)['res'] == 1).sum())
    print('base main2', base_w, '/', len(AA), flush=True)
    o2 = sim32.run(lay2, AA, AA+NN, L=0, maxf=900, trace=True); wi = np.where(o2['res'] == 1)[0]
    P2 = np.concatenate([np.stack([np.array(t[0])[wi], np.array(t[1])[wi]], 1) for t in o2['tr'][::3]])
    P2 = np.unique(np.round(P2/4)*4, axis=0)
    rng = np.random.default_rng(int(oh[0]*7 + oh[1]))
    while time.time() - t0 < secs:
        p = (float(rng.uniform(150, 1000)), float(rng.uniform(60, 600)))
        if min(np.hypot(p[0]-q[0], p[1]-q[1]) - r for q, r in [(Y.G, 120), (Y.PMO, 110), (Y.BH, 110), (Y.SHIP, 110), (oh, 100)]) < 0: continue
        if np.hypot(P2[:, 0]-p[0], P2[:, 1]-p[1]).min() < 268: continue
        on, off = [(1.0, 1.0), (1.5, 1.5), (1.0, 2.0), (2.0, 1.0)][rng.integers(0, 4)]
        per = int(round((on+off)*60)); pu = [dict(p=p, on=on, off=off, phase=0.0)]
        Ls = np.arange(0, per, 3); m1 = Y.main1(room=False, oh=oh, pulsar=pu)
        rs = [sim32.run(m1, [L], [L], L=L, maxf=700) for L in Ls]
        ok = np.array([r['res'][0] == 17 for r in rs]); o = dict(core_f=np.array([r['core_f'][0] for r in rs]))
        fr = ok.mean()
        if dbg: print("dbg", round(fr, 2), int((ok != np.roll(ok, 1)).sum()), np.round(p), on, off)
        if not (0.3 <= fr <= 0.65): continue
        # 한 덩어리(원형)
        ch = int((ok != np.roll(ok, 1)).sum())
        if ch != 2: continue
        Ls2 = np.arange(0, per, 6); mins = 10**9; tot = 0
        for L in Ls2:
            w = int((sim32.run(dict(lay2, pulsar=pu), L+AA, L+AA+NN, L=L, maxf=900)['res'] == 1).sum()); mins = min(mins, w); tot += w
        print('PU', round(fr, 2), 'main2 min', mins, 'avg', tot//len(Ls2), json.dumps(dict(p=p, on=on, off=off)),
              'core_f', int(np.median(o['core_f'][ok]) - np.median(Ls[ok])), flush=True)


if __name__ == '__main__' and sys.argv[1] == 'pu': puscan((float(sys.argv[2]), float(sys.argv[3])), float(sys.argv[4]), len(sys.argv) > 5)


def pul(p, on, off, oh):
    Y = Y_(); pu = [dict(p=p, on=on, off=off, phase=0.0)]; per = int(round((on+off)*60))
    m1 = Y.main1(room=False, oh=oh, pulsar=pu)
    s = ''.join('.' if sim32.run(m1, [L], [L], L=L, maxf=700)['res'][0] == 17 else 'x' for L in range(0, per, 3))
    print('main1', s)
    lay2 = dict(Y.main2(Y.ANSWER), pulsar=pu)
    for L in range(0, per, 6):
        w, As, Ns = tab2(lay2, Ls=(L,), Amax=120, Ast=6, maxf=900)
        print('L%3d' % L, w.sum(), ' '.join('%d-%d' % (Ns[r > 0].min(), Ns[r > 0].max()) if r.any() else '--' for r in w))


if __name__ == '__main__' and sys.argv[1] == 'pul': pul((float(sys.argv[2]), float(sys.argv[3])), float(sys.argv[4]), float(sys.argv[5]), (float(sys.argv[6]), float(sys.argv[7])))


def m1win(ph=0.0):
    Y = Y_(); per = int(round((Y.PU[0]['on']+Y.PU[0]['off'])*60)) if Y.PU else 1
    m1 = Y.main1(room=False, pulsar=[dict(p, phase=ph) for p in Y.PU])
    rs = [sim32.run(m1, [L], [L], L=L, maxf=900) for L in range(per)]
    s = ''.join('.' if r['res'][0] == 17 else CODE2.get(int(r['res'][0]), '?')[0] for r in rs)
    print('window', s.count('.'), '/', per); print(s)
    print('core_f-L', sorted(set(int(r['core_f'][0]) - L for L, r in enumerate(rs) if r['res'][0] == 17)))


if __name__ == '__main__' and sys.argv[1] == 'm1w': m1win(float(sys.argv[2]) if len(sys.argv) > 2 else 0.0)


def summ82():
    Y = Y_(); import t126, t127bps
    # 본 맵 1 + 방
    L = Y.TESS_L; m1 = Y.main1()
    c = int(sim32.run(Y.main1(room=False), [L], [L], L=L, maxf=900)['core_f'][0])
    A, N = Y.ROOM_A, Y.ROOM_N
    o = sim32.run(m1, [L, c+A], [L, c+A+N], L=L, maxf=2400)
    print('tess L', L, 'core_f', c, 'room push', [c+A, c+A+N], '->', CODE2[int(o['res'][1])], 'pt', int(o['pt'][1]), 'pt_f', int(o['pt_f'][1]))
    o = sim32.run(m1, [L], [L], L=L, maxf=7200); print('tess idle', CODE2[int(o['res'][0])], 'pt', int(o['pt'][0]), int(o['fr'][0]))
    lay2 = dict(Y.main2(Y.ANSWER), star=Y.STAR)
    for nm, (a, b) in [('base', Y.SOL), ('star', Y.STAR_SOL)]:
        o = sim32.run(lay2, [a], [b], L=Y.LAUNCH, maxf=1500)
        print(nm, CODE2[int(o['res'][0])], 'fr', int(o['fr'][0]), 'fuel_left %.3f' % o['fuel'][0], 'used %.0f%%' % (100*(b-a)/(Y.FUEL*60)), 'star', int(o['got'][0]))
    o = sim32.run(lay2, [0], [0], L=Y.LAUNCH, maxf=7200); print('main2 idle', CODE2[int(o['res'][0])], int(o['fr'][0]))
    for k in range(3):
        if k == Y.ANSWER: continue
        l = Y.main2(k)
        for nm, (a, b) in [('base', Y.SOL), ('star', Y.STAR_SOL), ('idle', (0, 0))]:
            o = sim32.run(l, [a], [b], L=Y.LAUNCH, maxf=1500); print('WRONG%d' % k, nm, CODE2[int(o['res'][0])], int(o['fr'][0]))
    w, As, Ns = tab2(Y.main2(Y.ANSWER)); fuelF = int(round(Y.FUEL*60)); used = np.broadcast_to(Ns/fuelF, w.shape)
    print('answer WIN', w.sum(), '/', w.size, '| hold', w[:, -1].sum(), 'tap(N<=3)', w[:, :3].sum(), 'fuel70-95', w[(used >= .7) & (used <= .95)].sum())
    for a in range(0, len(As), 20):
        ns = Ns[w[a] > 0]; print('  A', As[a], 'N', (ns.min(), ns.max(), len(ns)) if len(ns) else '-')


def wrong82():
    import t126, t127bps
    Y = Y_(); Ls = range(0, 180, 9); As = range(0, 200, 4); Ns = range(1, int(Y.FUEL*90)+2, 2)
    for k in range(3):
        lay2 = Y.main2(k); t0 = time.time()
        r = t126.wrong_grid(lay2, Ls, As, Ns, t127bps.items82(lay2), maxf=1500)
        print('P%d' % k, 'answer' if k == Y.ANSWER else 'wrong', r, 'sum', sum(r.values()), '%.0fs' % (time.time()-t0), flush=True)


if __name__ == '__main__' and sys.argv[1] == 'sum82': summ82()
if __name__ == '__main__' and sys.argv[1] == 'wrong82': wrong82()
