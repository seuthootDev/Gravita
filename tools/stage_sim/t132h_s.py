# T132h 본 맵 무작위 탐색: 펄서·중력건(행성 하나)을 본 맵 1 길에, 레이저를 본 맵 2 길에. 사용: python t132h_s.py <seed> <초>
import sys, time, json, math, numpy as np, sim33, t132h_lay as Y
PER = 300
LS1 = np.arange(0, PER, 3)
LS2 = np.arange(0, PER, 10); AS = np.arange(0, 121, 6); F = int(round(Y.FUEL*60)); NS = np.arange(1, F+1)
AA, NN = [g.ravel() for g in np.meshgrid(AS, NS, indexing='ij')]
M2P = [(590, 252), (630, 237), (665, 220), (698, 202), (728, 183), (547, 270)]
def path_d(p, pts): return min(math.hypot(p[0]-q[0], p[1]-q[1]) for q in pts)

Y.WB = (0, 0, 1440, 756)
def setup(c):
    Y.OH = tuple(c['oh']) if c.get('oh') else Y.OH
    Y.EXTRA_PL = [dict(p=tuple(c['pl']), cls=c['pcls'])] if c.get('pl') else []
    T = []
    if c.get('gun'): T.append(dict(kind='gun', p=tuple(c['gun']['p']), aim=c['gun']['aim'], reach=c['gun']['reach'], period=PER, phase=c['gun']['phase'], up=True, target=1))
    if c.get('las'): T.append(dict(kind='laser', p=tuple(c['las']['p']), aim=c['las']['aim'], reach=c['las']['reach'], period=c['las'].get('period', PER), phase=c['las']['phase']))
    Y.TURRETS = T
    Y.PULSARS = [dict(p=tuple(c['pu']['p']), on=c['pu']['on'], off=5.0-c['pu']['on'], phase=c['pu']['phase'])] if c.get('pu') else []

def m1(c):
    setup(c); lay = Y.main1(); out = np.zeros(len(LS1), bool); cf = np.zeros(len(LS1), int)
    for i, L in enumerate(LS1):
        o = sim33.run(lay, [L], [L], L=int(L), maxf=int(L)+600)
        out[i] = o['res'][0] == 17; cf[i] = o['core_f'][0]
    return out, cf

def m1fast(c):
    # 각 L마다 한 run이라 느림 -> 묶음: shift 없이 L별 호출 대신, 같은 L 묶음이 불가하므로 그대로
    return m1(c)

def m2(c, k=0):
    setup(c); lay = Y.main2(k); W = []
    for L in LS2:
        o = sim33.run(lay, L+AA, L+AA+NN, L=int(L), maxf=int(L)+900, shift=0)
        W.append(o['res'] == 1)
    return np.array(W).reshape(len(LS2), len(AS), len(NS))

P1 = [(641, 259), (700, 253), (753, 243), (806, 234), (858, 224), (911, 215), (964, 205), (1017, 196), (1069, 186), (1122, 176), (1175, 167), (1227, 157), (1280, 148)]
def near(rng, i0, i1, d0, d1):
    q = P1[int(rng.integers(i0, i1))]; a = rng.uniform(0, 2*np.pi); d = rng.uniform(d0, d1)
    return (float(q[0] + d*math.cos(a)), float(q[1] + d*math.sin(a)))

def rnd(rng):
    c = {}
    io = int(rng.integers(6, 12)); q = P1[io]
    c['oh'] = (float(q[0] + rng.uniform(-30, 30)), float(q[1] + rng.uniform(-40, 40)))
    c['pu'] = dict(p=near(rng, max(io-5, 2), io+1, 110, 250), on=float(rng.choice([1.5, 2.0, 2.5])), phase=float(rng.uniform(0, 5)))
    c['pcls'] = int(rng.choice([0, 1])); c['pl'] = near(rng, max(io-5, 2), io+1, 90, 200)
    body = [40, 50][c['pcls']]
    ga = rng.uniform(0, 2*np.pi); gd = rng.uniform(90, 180)
    gp = (c['pl'][0] + gd*math.cos(ga), c['pl'][1] + gd*math.sin(ga))
    c['gun'] = dict(p=(float(gp[0]), float(gp[1])), aim=float(math.degrees(ga+math.pi)), reach=float(gd-body), phase=float(rng.uniform(0, 5)))
    c['las'] = None
    return c

def ok_geom(c):
    P = [c['pu']['p'], c['pl'], c['gun']['p']]; OH = c['oh']
    if any(not (30 < p[0] < 1410 and 30 < p[1] < 726) for p in P): return False
    M2 = [(547, 270), (590, 252), (665, 220), (698, 202), (380, 324), (462, 309)]
    if path_d(c['pu']['p'], M2) < 270 or path_d(c['pl'], M2) < 250: return False
    if math.hypot(c['pu']['p'][0]-c['pl'][0], c['pu']['p'][1]-c['pl'][1]) < 110: return False
    if math.hypot(c['pl'][0]-OH[0], c['pl'][1]-OH[1]) < 120: return False
    if math.hypot(c['pu']['p'][0]-OH[0], c['pu']['p'][1]-OH[1]) < 90: return False
    if math.hypot(c['pl'][0]-Y.MGR['p'][0], c['pl'][1]-Y.MGR['p'][1]) < 150: return False
    if math.hypot(c['pu']['p'][0]-Y.G[0], c['pu']['p'][1]-Y.G[1]) < 300: return False
    if math.hypot(c['pl'][0]-Y.G[0], c['pl'][1]-Y.G[1]) < 260: return False
    return True

if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time(); k = 0; cnt = [0]*5
    while time.time() - t0 < secs:
        c = rnd(rng); c['las'] = None
        if not ok_geom(c): continue
        k += 1
        w1, cf = m1(c); f1 = w1.mean()
        if not (0.3 <= f1 <= 0.6): continue
        cnt[0] += 1
        c2 = dict(c, pu=None); f1p = m1(c2)[0].mean(); c3 = dict(c, gun=None); f1g = m1(c3)[0].mean()
        if abs(f1p - f1) < 0.12 or abs(f1g - f1) < 0.12: continue
        cnt[1] += 1
        W = m2(c); fl = W.any((1, 2)).mean()
        if W.sum() < 3000: continue
        cnt[2] += 1
        W0 = m2(c, k=-1)
        print('W0', int(W0.sum()), json.dumps(dict(c=c, f1=float(f1), f1p=float(f1p), f1g=float(f1g), f2=float(fl), win2=int(W.sum()))), flush=True)
        if W0.sum() > 0: continue
        cnt[3] += 1
        import t132h_ps as P
        if any(P.wins(P.el_lay({})).values()): continue
        print('HIT', json.dumps(dict(c=c, f1=float(f1), f1p=float(f1p), f1g=float(f1g), f2=float(fl), win2=int(W.sum()))), flush=True)
    print('tried', k, cnt)
