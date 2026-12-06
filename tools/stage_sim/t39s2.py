# T39 배치 탐색 2판: t39s의 거름에 (1) 저장 해법용 연료 70~95% WIN, (2) 달 끔 검사를 한 주기 이상 L로, (3) 창 앞 0.5초 실패 자리 확보를 더함.
# python t39s2.py <seed> <count> [out.jsonl]
import sys, json, copy, numpy as np
from sim9m import run, GX, GY, PLANET
from t39 import BASE
LS = 4; NS = 3; LMAX = 900; START = 200


def runs(v, need):
    best = cur = 0; s = None; bs = None
    for i, x in enumerate(v):
        if x:
            if cur == 0: s = i
            cur += 1
            if cur > best: best = cur; bs = (s, i)
        else: cur = 0
    return best, bs


def grid(lay, Ls, ns, **kw):
    ff = int(round(lay['fuel']*60)); lens = list(range(ns, ff+1, ns)) + [10**6]
    g = [(L, n) for L in Ls for n in lens]
    Lv = np.array([a for a, _ in g]); N = np.array([b for _, b in g])
    H = run(lay, Lv, Lv, Lv+N, raster=True, maxf=int(Ls[-1])+800, **kw)['H']
    return lens, H.reshape(len(Ls), len(lens), len(GX), len(GY)), ff


def cell_ok(lay, gx, gy):
    if gx > 690 and gy > 540: return False
    if gx < 370 and gy < 110: return False
    if gx < 380 and gy > 570: return False
    if np.hypot(gx-lay['ship'][0], gy-lay['ship'][1]) < 200: return False
    for i, p in enumerate(lay['planets']):
        d = np.hypot(gx-p['p'][0], gy-p['p'][1])
        if d < PLANET[p['cls']][0]+60 or abs(d - lay['moons'][i]['R']) < 45: return False
    return True


def score(lay, top=3):
    Ls = np.arange(0, LMAX, LS); lens, Ha, ff = grid(lay, Ls, NS)
    need = int(np.ceil(30/NS)); R = Ha[:, :-1]
    run_ok = np.zeros(R.shape[:1]+R.shape[2:], bool); cnt = np.zeros_like(run_ok, int)
    for j in range(R.shape[1]):
        cnt = np.where(R[:, j], cnt+1, 0); run_ok |= cnt >= need
    G = run_ok | Ha[:, -1]
    la = np.array(lens[:-1]); band = (la >= 0.7*ff) & (la <= 0.95*ff)
    B = R[:, band].any(1)  # [L,gx,gy]
    anyW = Ha.any(1)
    cand = []
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            if not cell_ok(lay, gx, gy): continue
            v = G[:, a, b].copy(); v[Ls < START] = False
            best, bs = runs(v, 0)
            if best*LS < 96: continue
            s = Ls[bs[0]]; e = Ls[bs[1]]
            if not B[bs[0]:bs[1]+1, a, b].any(): continue
            pre = (Ls >= s-START) & (Ls <= s-START+30)
            if anyW[pre, a, b].any(): continue
            cand.append((best*LS, int(s), int(e), a, b))
    if not cand: return []
    # 달 끔: 남은 달 한 주기(최대 1600) 동안 WIN 0
    cand.sort(reverse=True); cand = cand[:8]; out = []
    offs = []
    for k in range(len(lay['moons'])):
        mo = [i != k for i in range(len(lay['moons']))]
        other = [m for i, m in enumerate(lay['moons']) if i != k]
        T = min(1600, int(max(2*np.pi/abs(m['w'])*60 for m in other)))
        Lk = np.arange(0, T, 8); _, Hk, _ = grid(lay, Lk, 6, moon_on=mo)
        offs.append(Hk.any((0, 1)))
    for w, s, e, a, b in cand:
        if any(o[a, b] for o in offs): continue
        out.append((w, s, e, [int(GX[a]), int(GY[b])]))
    return out[:top]


def perturb(rng):
    lay = copy.deepcopy(BASE)
    lay['fuel'] = float(rng.choice([1.0, 1.1, 1.2, 1.35, 1.5, 1.7]))
    lay['moons'][0]['R'] = int(rng.choice([160, 173, 185]))
    lay['moons'][1]['R'] = int(rng.choice([125, 140, 155]))
    for m in lay['moons']:
        m['ph'] = round(float(rng.uniform(0, 2*np.pi)), 4)
        m['w'] = round(float(rng.uniform(0.15, 0.4) * rng.choice([-1, 1])), 3)
    sp = rng.uniform(45, 90); an = np.radians(rng.uniform(-15, 10))
    lay['v0'] = [int(sp*np.cos(an)), int(sp*np.sin(an))]
    lay.pop('G'); lay.pop('star')
    return lay

if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); fn = sys.argv[3] if len(sys.argv) > 3 else None
    rng = np.random.default_rng(seed)
    for k in range(cnt):
        lay = perturb(rng); s = score(lay)
        if s:
            print(seed, k, s[0], flush=True)
            if fn:
                with open(fn, 'a') as fh: fh.write(json.dumps(dict(lay=lay, top=s)) + '\n')
