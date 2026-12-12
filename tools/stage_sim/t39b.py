# T39b Stage 9 타이밍 크게 넓히기 탐색. 기하(행성 둘·출발점) 그대로, 두 달을 느리게 + 연료를 늘려 창·길이 폭을 2배 이상으로.
# 좋은 L(새 기준) = 끝까지 꾹으로 밀기 시작을 0~ABAND 프레임 늦춰도 모두 WIN(방치는 실패). 길이 폭은 후보만 따로 잰다(band_ok는 옛 길이 기준). 창 = 좋은 L & 같은 L 달 A/B 끔 실패의 최장 연속.
# python t39b.py <seed> <count> [out.jsonl]   (배치 하나 약 10초 — timeout 290 안에 20개 안팎)
import sys, json, copy, time, numpy as np
from sim9m import GX, GY, run
from t39s2 import grid, runs, cell_ok
from t39h import D
LS = 4; NS = 3; LMAX = 820; BAND = 18; PRE = 60


def band_ok(H, ff):
    # H [L, lens(+full), gx, gy] -> 좋은 L 표 [L,gx,gy] (끝까지 꾹 WIN + 위에서 이어진 길이 폭 >= BAND)
    R = H[:, :-1]; c = H[:, -1].astype(int)*0
    run = np.zeros(R.shape[:1]+R.shape[2:], int); alive = np.ones_like(run, bool)
    for j in range(R.shape[1]-1, -1, -1):
        alive &= R[:, j]; run += alive
    return H[:, -1] & (run*NS >= BAND), run*NS


DS = 6; DMAX = 150; ABAND = int(__import__("os").environ.get("ABAND", 48))


def gridA(lay, Ls, **kw):
    # (출발 L, 밀기 시작 늦춤 d) 격자, 끝까지 꾹. H [L, d, gx, gy]
    ds = list(range(0, DMAX, DS)) + [10**5]   # 마지막 = 안 밂(방치)
    g = [(L, d) for L in Ls for d in ds]
    Lv = np.array([a for a, _ in g]); A = Lv + np.array([b for _, b in g])
    H = run(lay, Lv, A, A + 10**6, raster=True, maxf=int(Ls[-1])+900, **kw)['H']
    return ds, H.reshape(len(Ls), len(ds), len(GX), len(GY))


def score(lay, top=3):
    Ls = np.arange(0, LMAX, LS); ds, H = gridA(lay, Ls)
    R = H[:, :-1]; run_ = np.zeros(R.shape[:1]+R.shape[2:], int); alive = np.ones_like(run_, bool)
    for j in range(R.shape[1]):
        alive &= R[:, j]; run_ += alive
    bw = run_*DS; G = bw >= ABAND; anyW = H.any(1)
    G &= ~H[:, -1]   # 방치 WIN이면 그 L은 안 됨
    vis = np.zeros((len(GX), len(GY)), bool)
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            vis[a, b] = not (gx > 660 and gy > 450) and cell_ok(lay, gx, gy) and G[:, a, b].sum()*LS >= 200
    if not vis.any(): return []
    for k in range(2):
        mo = [i != k for i in range(2)]; _, Hk = gridA(lay, Ls, moon_on=mo); G = G & ~Hk.any(1)
    out = []
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            if not vis[a, b]: continue
            v = G[:, a, b].copy(); v[Ls < PRE] = False; w, bs = runs(v, 0)
            if w*LS < int(__import__("os").environ.get("WMIN", 200)): continue
            s = Ls[bs[0]]; e = Ls[bs[1]]
            if anyW[Ls < PRE, a, b].any(): continue
            mb = int(bw[bs[0]:bs[1]+1, a, b].min())
            out.append((int(w*LS), int(s), int(e), mb, [int(gx), int(gy)]))
    out.sort(reverse=True); return out[:top]


def perturb(rng, Lc=260):
    # 지역 탐색: 달 0.5~0.8배(창 위치 유지하도록 phase 당김) + 작은 phase 흔들림, 연료 0.8~1.2, v0 = D 근처
    lay = copy.deepcopy(D)
    lay['fuel'] = float(rng.choice([0.8, 0.9, 1.0, 1.1, 1.2]))
    s = rng.uniform(0.5, 0.8)
    for m in lay['moons']:
        w2 = m['w']*s
        m['ph'] = round(float((m['ph'] + (m['w']-w2)*Lc/60 + rng.normal(0, 0.12)) % (2*np.pi)), 4); m['w'] = round(float(w2), 4)
    sp = np.hypot(78, -12)*rng.uniform(0.8, 1.25); an = np.arctan2(-12, 78) + np.radians(rng.uniform(-5, 5))
    lay['v0'] = [int(round(sp*np.cos(an))), int(round(sp*np.sin(an)))]
    lay.pop('G', None)
    if __import__("os").environ.get("MODE") == "near":
        # 후보 근처(T39b 1차 히트 61/15)
        lay = {"ship": [80, 299], "v0": [63, -11], "fuel": 1.1, "planets": [{"p": [386, 444], "cls": 1}, {"p": [749, 339], "cls": 0}],
               "moons": [{"c": 0, "cls": 1, "R": 173, "w": -0.1491, "ph": 0.7446}, {"c": 1, "cls": 2, "R": 155, "w": 0.166, "ph": 1.4008}]}
        lay['fuel'] = float(rng.choice([1.0, 1.05, 1.1, 1.15]))
        for m in lay['moons']:
            m['w'] = round(m['w']*rng.uniform(0.9, 1.1), 4); m['ph'] = round(float((m['ph'] + rng.normal(0, 0.06)) % (2*np.pi)), 4)
        lay['v0'] = [int(round(lay['v0'][0]*rng.uniform(0.9, 1.1))), int(round(lay['v0'][1] + rng.uniform(-3, 3)))]
        return lay
    if __import__("os").environ.get("MODE") == "cap":
        # 속도 상한 모드: 상한에 닿은 뒤 더 밀어도 같은 길 = 길이·밀기 시작 폭이 넓어짐. phase는 아무 데나.
        lay['vmax'] = float(rng.choice([130, 150, 170, 200])); lay['fuel'] = float(rng.choice([1.2, 1.5, 1.8]))
        for m in lay['moons']: m['ph'] = round(float(rng.uniform(0, 2*np.pi)), 4)
    return lay


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); fn = sys.argv[3] if len(sys.argv) > 3 else None
    rng = np.random.default_rng(seed); t = time.time()
    for k in range(cnt):
        lay = perturb(rng); s = score(lay)
        if s:
            print(seed, k, s, json.dumps(lay), flush=True)
            if fn:
                with open(fn, 'a') as fh: fh.write(json.dumps(dict(lay=lay, top=s)) + '\n')
        if time.time()-t > 270: print('time stop at', k); break
    print('sec', round(time.time()-t, 1))
