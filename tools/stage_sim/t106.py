# T106 sim23(numba) == sim22 검사 + 속도 측정.  사용: python t106.py [eq [seed 수] | speed]
#  eq: 테스트 표 배치(t91·t96c_fin) + Stage 52~55 배치(문서 json, 55는 t96d 피날레 포함) + 50·51 탐색 배치 + 무작위 "모든 기믹" 배치에
#      무작위 (A,B,L,A2,B2,A3,B3,shift,아이템,끔 인자)를 sim22와 sim23에 같이 넣고 출력 dict 전 키(trace 포함)를 비트까지 비교한다.
import sys, time, json, numpy as np
import sim22, sim23, t91, t96c_fin, t50lays, t51lays

S52 = json.loads('{"fuel":1.0,"ship":[90,222],"v0":[176,0],"planets":[{"cls":0,"p":[557,145],"ab":"magnetar","spin":-1,"phase":3.3}],"wind":[{"p":[382,223],"size":[273,128],"ang":46}],"G":[396,478],"star":[660,178]}')
S53 = json.loads('{"fuel":0.5,"ship":[90,198],"v0":[113,0],"planets":[{"cls":0,"p":[401,105],"ab":"magnetar","spin":1,"phase":3.7},{"cls":0,"p":[551,386],"ab":"mag","spin":-1}],"G":[760,320],"star":[462,174]}')
S54 = json.loads('{"fuel":0.4,"ship":[90,173],"v0":[86,0],"planets":[{"cls":0,"p":[392,102],"ab":"magnetar","spin":1,"phase":1.6},{"cls":1,"p":[650,102]}],"geo":[{"p":[534,255],"r":77,"flip":2.5,"phase":0.0}],"G":[708,348],"star":[296,128]}')
S55 = json.loads('{"fuel":0.75,"ship":[100,780],"v0":[180,0],"wb":[0,0,1600,900],"vmax":410,"rail":[{"pts":[[220,780],[420,750],[560,640],[680,560]]}],"G":[1500,372],"GR":72.0,"charger":[[738,521]],"planets":[{"cls":0,"p":[879,308],"ab":"magnetar","spin":1,"phase":0.0},{"cls":1,"p":[1108,506]}],"star":[1308,396]}')
FIN_MAGS = [dict(cls=0, p=[1965, 463], ab='magnetar', spin=-1, phase=0.0), dict(cls=0, p=[2144, 244], ab='magnetar', spin=1, phase=0.0),
            dict(cls=0, p=[2367, 463], ab='magnetar', spin=-1, phase=0.0), dict(cls=0, p=[2532, 246], ab='magnetar', spin=1, phase=0.0)]
S55F = dict(S55, wb=[0, 0, 2832, 900], wind=[dict(p=[2450, 332], size=[200, 140], ang=-8.8, acc=120)],
            rail=S55['rail'] + [dict(pts=[[1488, 398], [1580, 402], [1680, 392], [1770, 372]])],
            fin=dict(p=[1500, 372], r=72, G=[2611, 361], boosters=FIN_MAGS, vmax=900.0, maxf=600))
S55F.pop('G'); S55F.pop('GR')
ITEMS = [None, 'gravity_up', 'gravity_down', 'gravity_off', 'gravity_invert', 'ability_off']


def kitchen(rng):
    """모든 기믹을 조금씩 섞은 무작위 배치(1600×900)."""
    U = lambda a, b: float(rng.uniform(a, b)); P = lambda: [round(U(200, 1400)), round(U(100, 800))]
    abs_ = ['ice', 'fire', 'mag', 'magnetar', 'sprite', 'wind', 'frb', 'blue', 'giant', 'tgf', None]
    planets = []
    for _ in range(rng.integers(1, 5)):
        ab = abs_[rng.integers(len(abs_))]
        p = dict(cls=int(rng.integers(3)), p=P())
        if ab: p.update(ab=ab, spin=int(rng.choice([-1, 1])), phase=round(U(0, 5), 2), dir=round(U(0, 360)), fan=round(U(0, 360)))
        if rng.random() < 0.2: p['item'] = ITEMS[rng.integers(len(ITEMS))]
        planets.append(p)
    lay = dict(fuel=round(U(0.3, 2.0), 2), ship=[100, round(U(150, 750))], v0=[round(U(60, 300)), round(U(-80, 80))], wb=[0, 0, 1600, 900],
               vmax=float(rng.choice([250.0, 350.0, 410.0, 600.0])), planets=planets, G=P(), star=P())
    if rng.random() < 0.4: lay['bh'] = [P()]; lay['bh_item'] = [ITEMS[rng.integers(4)]]
    if rng.random() < 0.3: lay['sun'] = [dict(p=P(), period=round(U(0, 5), 1), on=round(U(0.5, 2), 1), phase=round(U(0, 3), 2))]
    if rng.random() < 0.3: lay['storm'] = [dict(p=P(), r=40), dict(orbit=(800, 450, 300, 0.5, 1.0), r=35)]
    if rng.random() < 0.3: lay['ast'] = [dict(p=P(), v=(30, 10), period=6.0, phase=1.0), dict(orbit=(700, 400, 200, 0.8, 0.3))]
    if rng.random() < 0.4: lay['pulsar'] = [dict(p=P(), on=1.0, off=1.5, phase=0.3, item=ITEMS[rng.integers(4)])]
    if rng.random() < 0.5: lay['refl'] = [dict(p=P(), ang=U(-3, 3), len=180.0) for _ in range(rng.integers(1, 3))]
    if rng.random() < 0.4: lay['charger'] = [P()]
    if rng.random() < 0.4: lay['rail'] = [dict(pts=[[150, lay['ship'][1]], P(), P()])]
    if rng.random() < 0.4: lay['geo'] = [dict(p=P(), r=round(U(60, 200)), flip=round(U(1, 3), 1), phase=round(U(0, 2), 1))]
    if rng.random() < 0.4: lay['wind'] = [dict(p=P(), size=[300, 150], ang=round(U(0, 360)), acc=120)]
    if rng.random() < 0.4: lay['clouds'] = [dict(p=P(), r=120)]
    if rng.random() < 0.3: lay['worm'] = [dict(p=P(), partner=1, off=(0, 0)), dict(p=P(), partner=0, off=(30, 0))]
    if rng.random() < 0.3:
        lay.pop('G'); lay['fin'] = dict(p=P(), r=70, G=P(), vmax=900.0, maxf=600,
                                       boosters=[dict(cls=0, p=P(), ab='magnetar', spin=1)] if rng.random() < 0.5 else [])
    if rng.random() < 0.2: lay['ship_items'] = [rng.choice(['shield', 'fuel_boost'])]
    return lay


def rnd_args(rng, n, lay):
    NF = int(round(lay['fuel']*60)) + 20
    A = rng.integers(0, 300, n); B = A + rng.integers(0, NF, n)
    kw = dict(L=int(rng.integers(0, 200)), A2=rng.integers(0, 600, n), maxf=int(rng.choice([800, 2400])))
    kw['B2'] = kw['A2'] + rng.integers(0, 40, n)
    if rng.random() < 0.3: kw['A3'] = rng.integers(0, 900, n); kw['B3'] = kw['A3'] + rng.integers(0, 30, n)
    if rng.random() < 0.3: kw['shift'] = rng.integers(0, 300, n)
    if rng.random() < 0.2: kw['ship_items'] = (rng.choice(['shield', 'fuel_boost']),)
    for k in ('ability_on', 'refl_on', 'rail_on', 'geo_on', 'wind_on', 'jet_on', 'frb_once', 'charger_on', 'worm_on', 'pulsar_on_flag'):
        if rng.random() < 0.08: kw[k] = False
    return A, B, kw


def same(o1, o2):
    bad = []
    for k in o1:
        if k == 'tr':
            if len(o1['tr']) != len(o2['tr']) or any(not np.array_equal(a, b) for t1, t2 in zip(o1['tr'], o2['tr']) for a, b in zip(t1, t2)):
                bad.append('tr')
        elif not (np.array_equal(o1[k], o2[k], equal_nan=True) and o1[k].dtype == o2[k].dtype): bad.append(k)
    return bad


def cases(rng):
    out = [(nm, lay, L, kw) for nm, lay, L, kw in t91.CASES]
    out += [(nm, lay, 30, {}) for nm, lay in t96c_fin.CASES]
    out += [('s52', S52, 0, {}), ('s53', S53, 0, {}), ('s54', S54, 0, {}), ('s55', S55, 0, {}), ('s55fin', S55F, 0, {})]
    out += [('t50_' + k, v, 0, {}) for k, v in vars(t50lays).items() if isinstance(v, dict) and 'ship' in v]
    out += [('t51_' + k, t51lays.with_exit(v, t51lays.XP), 0, {}) for k, v in vars(t51lays).items() if isinstance(v, dict) and 'E' in v]
    return out


def eq(seed=0, cnt=60):
    rng = np.random.default_rng(seed); fails = 0; tot = 0; codes = {}
    todo = [(nm, lay, L, kw) for nm, lay, L, kw in cases(rng)] + [('kitchen%d' % i, kitchen(rng), 0, {}) for i in range(cnt)]
    for nm, lay, L0, kw0 in todo:
        for rep in range(3):
            n = 200 if rep < 2 else 12
            A, B, kw = rnd_args(rng, n, lay)
            if rep == 0: kw['L'] = L0; kw.update(kw0)
            kw['trace'] = rep == 2
            o1 = sim22.run(lay, A, B, **kw); o2 = sim23.run(lay, A, B, **kw)
            bad = same(o1, o2); tot += n
            for c in o1['res']: codes[int(c)] = codes.get(int(c), 0) + 1
            if bad: fails += 1; print('DIFF', nm, rep, bad, flush=True)
    # 스크립트가 쓰는 상수 바꿔 끼우기(t96y 링 끔 SGR_STEP, t91bend MGR_*) — 두 모듈에 같이 넣고 비교
    for nm, val in (('SGR_STEP', 1e-6), ('MGR_MARGIN', 45.0), ('MGR_TURN', 4.2), ('ICE_DRAG', 0.9), ('HEAT_RATE', 0.8)):
        old = getattr(sim22, nm); setattr(sim22, nm, val); setattr(sim23, nm, val)
        try:
            for lay in (S52, S53, S55, S55F, kitchen(rng), kitchen(rng)):
                A, B, kw = rnd_args(rng, 200, lay); bad = same(sim22.run(lay, A, B, **kw), sim23.run(lay, A, B, **kw)); tot += 200
                if bad: fails += 1; print('DIFF patch', nm, bad, flush=True)
        finally: setattr(sim22, nm, old); setattr(sim23, nm, old)
    print('cases', len(todo), 'runs', tot, 'fails', fails, 'result codes', dict(sorted(codes.items())))


def speed():
    rng = np.random.default_rng(1); lay = S55F
    NN = np.repeat(np.arange(0, 46, 3), 100); AA = np.tile(np.arange(0, 400, 4), 16)
    sim23.run(lay, AA[:2], AA[:2] + NN[:2])  # 컴파일/캐시 로드
    for nm, mod in (('sim22', sim22), ('sim23', sim23)):
        t = time.time(); o = mod.run(lay, AA, AA + NN, maxf=2400, shift=rng.integers(0, 300, len(AA)) * 0); dt = time.time() - t
        print(nm, 'n', len(AA), '%.2fs' % dt, 'WIN', int((o['res'] == 1).sum()))
    for lay_nm, lay in (('s54', S54), ('s52', S52)):
        A = np.arange(0, 300); B = A + 24
        ts = []
        for mod in (sim22, sim23):
            t = time.time(); mod.run(lay, A, B, maxf=2400); ts.append(time.time() - t)
        print(lay_nm, 'n', len(A), 'sim22 %.2fs sim23 %.3fs x%.0f' % (ts[0], ts[1], ts[0] / ts[1]))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'speed': speed()
    else: eq(*(int(a) for a in sys.argv[2:4]))
