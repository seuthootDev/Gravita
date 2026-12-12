# T123 Stage 9 컨셉 다시 만들기 탐색: 달 하나(얼음 행성) + 정지 화산 행성 연쇄. 신호 = 달 하나가 눈에 띄는 자리.
# 좋은 L = 끝까지 꾹으로 밀기 시작을 0~ABAND 늦춰도 모두 WIN, 방치 실패, 같은 L 달 끔이면 어떤 늦춤도 WIN 0.
# python t123.py <seed> <count> [out.jsonl]    (배치 하나 약 8~12초 — timeout 290 안에 20개 안팎)
import sys, os, json, time, numpy as np
from sim9m import GX, GY, PLANET, run
from t39s2 import runs
LS = 4; LMAX = 900; PRE = 45; DS = 8; DMAX = 120
ABAND = int(os.environ.get("ABAND", 32)); WMIN = int(os.environ.get("WMIN", 240))
BASE = {"ship": [80, 299], "planets": [{"p": [386, 444], "cls": 1}, {"p": [749, 339], "cls": 0}]}


def cell_ok(lay, gx, gy):
    if gx > 660 and gy > 450: return False          # 아이템 바·출발 패널
    if gx < 370 and gy < 110: return False          # HUD 제목
    if gx < 380 and gy > 570: return False          # 조작 안내
    if gx > 1100 or gy < 60 or gy > 600: return False
    if np.hypot(gx-lay['ship'][0], gy-lay['ship'][1]) < 220: return False
    for p in lay['planets']:
        if np.hypot(gx-p['p'][0], gy-p['p'][1]) < PLANET[p['cls']][0]+55: return False
    m = lay['moons'][0]; c = lay['planets'][m['c']]['p']
    if abs(np.hypot(gx-c[0], gy-c[1]) - m['R']) < 40: return False
    return True


def gridA(lay, Ls, **kw):
    ds = list(range(0, DMAX, DS)) + [10**5]
    g = [(L, d) for L in Ls for d in ds]
    Lv = np.array([a for a, _ in g]); A = Lv + np.array([b for _, b in g])
    r = run(lay, Lv, A, A + 10**6, raster=True, maxf=int(Ls[-1])+900, **kw)
    return ds, r['H'].reshape(len(Ls), len(ds), len(GX), len(GY))


def score(lay, top=3):
    Ls = np.arange(0, LMAX, LS); ds, H = gridA(lay, Ls)
    R = H[:, :-1]; rn = np.zeros(R.shape[:1]+R.shape[2:], int); alive = np.ones_like(rn, bool)
    for j in range(R.shape[1]):
        alive &= R[:, j]; rn += alive
    bw = rn*DS; G = (bw >= ABAND) & ~H[:, -1]; anyW = H.any(1)
    vis = np.zeros((len(GX), len(GY)), bool)
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            vis[a, b] = cell_ok(lay, gx, gy) and G[:, a, b].sum()*LS >= WMIN and not anyW[Ls < PRE, a, b].any() and not H[:, -1, a, b].any()
    if not vis.any(): return []
    _, Hk = gridA(lay, Ls, moon_on=[False]); G = G & ~Hk.any(1)
    out = []
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            if not vis[a, b]: continue
            v = G[:, a, b].copy(); v[Ls < PRE] = False; w, bs = runs(v, 0)
            if w*LS < WMIN: continue
            out.append((int(w*LS), int(Ls[bs[0]]), int(Ls[bs[1]]), int(bw[bs[0]:bs[1]+1, a, b].min()), [int(gx), int(gy)]))
    out.sort(reverse=True); return out[:top]


def moon_deg(lay, f):
    m = lay['moons'][0]; a = m['ph'] + m['w']*f/60
    return round(float(np.degrees(a) % 360), 1)   # 0 = 3시, 90 = 6시(화면 y 아래), 270 = 12시


def sample(rng):
    lay = json.loads(json.dumps(BASE))
    sp = rng.uniform(45, 90); an = np.radians(rng.uniform(-18, 8))
    lay['v0'] = [int(round(sp*np.cos(an))), int(round(sp*np.sin(an)))]
    lay['fuel'] = float(rng.choice([1.0, 1.1, 1.2, 1.3, 1.5]))
    w = rng.uniform(0.1, 0.24)*rng.choice([-1, 1])
    lay['moons'] = [{"c": 0, "cls": int(rng.choice([1, 2])), "R": int(rng.choice([150, 165, 180, 195])), "w": round(float(w), 4),
                     "ph": round(float(rng.uniform(0, 2*np.pi)), 4)}]
    return lay


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); fn = sys.argv[3] if len(sys.argv) > 3 else None
    rng = np.random.default_rng(seed); t = time.time()
    for k in range(cnt):
        lay = sample(rng); s = score(lay)
        if s:
            w, a, b = s[0][0], s[0][1], s[0][2]
            print(seed, k, s, 'moon', moon_deg(lay, a), '->', moon_deg(lay, b), json.dumps(lay), flush=True)
            if fn:
                with open(fn, 'a') as fh: fh.write(json.dumps(dict(lay=lay, top=s)) + '\n')
        if time.time()-t > 260: print('time stop at', k); break
    print('sec', round(time.time()-t, 1))
