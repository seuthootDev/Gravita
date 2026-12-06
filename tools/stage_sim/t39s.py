# T39 배치 탐색: 지금 Stage 9 기하를 두고 연료·달 위상·달 B 속도·출발 속도를 흔든다. Goal은 래스터로 고른다.
# python t39s.py <seed> <count> [out.jsonl]
import sys, json, copy, numpy as np
from sim9m import run, GX, GY, PLANET
from t39 import BASE
LS = 4; NS = 3; LMAX = 720


def longest(v):
    best = cur = 0; end = -1
    for i, x in enumerate(v):
        cur = cur+1 if x else 0
        if cur > best: best = cur; end = i
    return best, end


def score(lay, top=3):
    ff = int(round(lay['fuel']*60)); lens = list(range(NS, ff+1, NS)) + [10**6]
    Ls = np.arange(0, LMAX, LS); g = [(L, n) for L in Ls for n in lens]
    Lv = np.array([a for a, _ in g]); N = np.array([b for _, b in g])
    Ha = run(lay, Lv, Lv, Lv+N, raster=True, maxf=1500)['H'].reshape(len(Ls), len(lens), len(GX), len(GY))
    H0 = run(lay, Lv, Lv, Lv+N, moon_on=[False, True], raster=True, maxf=1500)['H'].any(0)
    H1 = run(lay, Lv, Lv, Lv+N, moon_on=[True, False], raster=True, maxf=1500)['H'].any(0)
    need = int(np.ceil(30/NS)); out = []
    # 길이 방향 연속 need개 이상 WIN
    R = Ha[:, :-1]
    run_ok = np.zeros(R.shape[:1]+R.shape[2:], bool)
    cnt = np.zeros(R.shape[:1]+R.shape[2:], int)
    for j in range(R.shape[1]):
        cnt = np.where(R[:, j], cnt+1, 0); run_ok |= cnt >= need
    G = run_ok | Ha[:, -1]  # [L, gx, gy]
    early = Ha[Ls < 30].any((0, 1))
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            if H0[a, b] or H1[a, b] or early[a, b]: continue
            if gx > 690 and gy > 540: continue
            if gx < 370 and gy < 110: continue
            if np.hypot(gx-lay['ship'][0], gy-lay['ship'][1]) < 200: continue
            bad = False
            for i, p in enumerate(lay['planets']):
                d = np.hypot(gx-p['p'][0], gy-p['p'][1])
                if d < PLANET[p['cls']][0]+60: bad = True
                if abs(d - lay['moons'][i]['R']) < 45: bad = True
            if bad: continue
            best, end = longest(G[:, a, b])
            if best == 0: continue
            out.append((best*LS, int(Ls[end-best+1]), [int(gx), int(gy)], int(Ha[:, :, a, b].sum())))
    out.sort(reverse=True)
    return out[:top]


def perturb(rng):
    lay = copy.deepcopy(BASE)
    lay['fuel'] = float(rng.choice([0.9, 1.0, 1.1, 1.2, 1.35, 1.5]))
    lay['moons'][0]['ph'] = round(float(rng.uniform(0, 2*np.pi)), 4)
    lay['moons'][0]['w'] = round(float(rng.uniform(-0.35, -0.15)), 3)
    lay['moons'][1]['ph'] = round(float(rng.uniform(0, 2*np.pi)), 4)
    lay['moons'][1]['w'] = round(float(rng.uniform(0.12, 0.6) * rng.choice([-1, 1])), 3)
    lay['v0'] = [int(rng.uniform(45, 90)), int(rng.uniform(-15, 15))]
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
