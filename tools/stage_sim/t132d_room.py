# T132d 방 탐색: 83 방(뒤집음) + 방 행성 둘레 달 무작위. 진입 때 E(본 맵 1 L 창 0..104)마다 (A 0..60, N 1..90) → 포인트.
import sys, time, json, numpy as np, sim33 as S, t132d_lay as Y
TF = 90
def room_lay(moon, E):
    lay = dict(ship=(-3000.0, 300.0), v0=(1.0, 0.0), wb=Y.WB, fuel=TF/60, planets=[dict(p=Y.gl(Y.ROOM_PM), cls=Y.ROOM_CLS)],
               tess=dict(hole=[(-3000.0, 300.0)], room=dict(p=Y.ROOM_P, size=(1152, 648), entry=Y.ENTRY, vel=Y.EVEL), points=[Y.gl(p) for p in Y.PTS_L]))
    if moon:
        lay['moons'] = [dict(c=Y.gl(Y.ROOM_PM), cls=moon['cls'], R=moon['R'], w=moon['w'], ph=moon['ph'] + moon['w']*E/60.0)]
    return lay
def grid(moon, E, As=range(0, 61, 2)):
    lay = room_lay(moon, E)
    As = np.asarray(list(As)); Ns = np.arange(1, TF+1)
    AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
    o = S.run(lay, np.r_[0, 1+AA], np.r_[0, 1+AA+NN], L=0, maxf=1500)
    pt = np.where(o['res'] == 16, o['pt'], -1)
    return pt[0], pt[1:].reshape(len(As), len(Ns)), o['res'][1:].reshape(len(As), len(Ns))
def score(moon, Es=range(0, 105, 13)):
    mins = []; trow = []; idle = []
    for E in Es:
        i0, g, r = grid(moon, E)
        a = (g == Y.ANSWER); idle.append(i0)
        mins.append(int(a.sum())); trow.append(float(a.any(1).mean()))
    return min(mins), max(trow), min(trow), idle
def detail(m, Es=range(0, 105, 13)):
    for E in Es:
        i0, g, r = grid(m, E, As=range(0, 61, 3))
        s = []
        for i, a in enumerate(range(0, 61, 3)):
            ns = np.nonzero(g[i] == Y.ANSWER)[0] + 1
            s.append('%d:%d-%d' % (a, ns.min(), ns.max()) if len(ns) else '%d:-' % a)
        print('E%3d idle %d' % (E, i0), ' '.join(s))
def score2(m, Es=range(0, 105, 13)):
    goods = []; fr = []
    for E in Es:
        i0, g, r = grid(m, E, As=range(0, 61, 3))
        if i0 >= 0: return None
        gr = 0; anyr = 0
        for i in range(g.shape[0]):
            ns = np.nonzero(g[i] == Y.ANSWER)[0] + 1
            if len(ns): anyr += 1
            if len(ns) >= 6 and ns.max() < 84 and (ns.max() - ns.min() + 1) == len(ns): gr += 1
        goods.append(gr); fr.append(anyr / g.shape[0])
    return min(goods), max(fr)
def search2(seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        m = dict(cls=int(rng.integers(0, 3)), R=float(rng.uniform(95, 220)), w=float(rng.choice([-1, 1])*rng.uniform(0.6, 2.2)), ph=float(rng.uniform(0, 6.283)))
        s = score2(m, Es=(0, 52, 104)); k += 1
        if s and s[0] >= 3 and s[1] <= 0.8:
            s = score2(m)
            if s and s[0] >= 3 and s[1] <= 0.8: print('HIT', s, json.dumps(m), flush=True)
    print('tried', k)
if __name__ == '__main__' and sys.argv[1] == 's2': search2(int(sys.argv[2]), float(sys.argv[3]))
def score3(m, Es=range(0, 105, 8)):
    lo = []; hi = []
    for E in Es:
        i0, g, r = grid(m, E, As=(0,))
        if i0 >= 0: return None
        ns = np.nonzero(g[0] == Y.ANSWER)[0] + 1
        if len(ns) < 7 or ns.max() >= 84 or (ns.max() - ns.min() + 1) != len(ns): return None
        lo.append(int(ns.min())); hi.append(int(ns.max()))
    return lo, hi
if __name__ == '__main__' and sys.argv[1] == 's3':
    rng = np.random.default_rng(int(sys.argv[2])); t0 = time.time(); k = 0
    while time.time() - t0 < float(sys.argv[3]):
        m = dict(cls=int(rng.integers(0, 3)), R=float(rng.uniform(95, 220)), w=float(rng.choice([-1, 1])*rng.uniform(0.6, 2.2)), ph=float(rng.uniform(0, 6.283)))
        s = score3(m, Es=(0, 52, 104)); k += 1
        if s and (max(s[0]) - min(s[0]) >= 8 or max(s[1]) - min(s[1]) >= 8):
            s = score3(m)
            if s and max(s[0]) - min(s[0]) >= 10: print('HIT', s, json.dumps(m), flush=True)
    print('tried', k)
