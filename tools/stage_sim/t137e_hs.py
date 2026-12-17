# T137e 깔때기 피날레 무작위 탐색: python t137e_hs.py <seed> <secs> → t137e_hs_<seed>.json (ok ≥ 0.9, plain 낮은 순)
import sys, json, time, numpy as np, t137e_horn as Hn, t137e_fin as F
def U(r, a, b): return float(r.uniform(a, b))
def gen(r):
    yb = U(r, 230, 300); xl = U(r, 1310, 1370); xr = xl + U(r, 160, 260); dx = U(r, -10, 50)
    walls = [((U(r, 1360, 1440), U(r, 420, 480)), (xr + U(r, -30, 10), yb + U(r, -10, 40))),
             ((xl, yb), (xl - dx, U(r, 40, 80))), ((xr, yb - U(r, 0, 30)), (xr + dx, U(r, 40, 80)))]
    ln2 = []
    for side in (-1, 1):
        if r.random() < 0.85:
            x = (xl - U(r, 60, 120)) if side < 0 else (xr + U(r, 60, 120)); y = U(r, 90, 300)
            ln2.append((x, y))
    if not ln2: return None
    for p in ln2:
        if np.hypot(p[0] - F.G0[0], p[1] - F.G0[1]) < 240 or not (40 < p[0] < 1688): return None
    G = ((xl + xr)/2 + U(r, -40, 40), U(r, 55, 110))
    return dict(walls=walls, ln2=ln2, G=G)
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; n = 0; sub = F.ent[::10]
    while time.time() - t0 < secs:
        P = gen(r)
        if not P: continue
        n += 1; l = Hn.build(P); s = F.score(l, sub[::3])
        if s < 0.8: continue
        ok, pl = Hn.evalP(l, sub)
        if ok < 0.9: continue
        print(round(ok, 3), 'plain', round(pl, 3), flush=True); best.append(({'ok': ok, 'plain': pl}, P)); best.sort(key=lambda o: o[0]['plain'] - o[0]['ok'])
        json.dump(best[:10], open(f't137e_hs_{seed}.json', 'w'), default=float)
    print('tries', n, 'kept', len(best), round(time.time() - t0))
