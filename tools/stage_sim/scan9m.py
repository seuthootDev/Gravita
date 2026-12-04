# T17 Stage 9 배치 탐색: 행성 A·B에 달이 하나씩(주기가 다름). python scan9m.py <seed> <count> [out.jsonl]
# 격자 = 출발 L(0..Lmax, step) × 출발과 동시에 누르는 길이. 달 0 끔·달 1 끔 래스터를 함께 돌려 Goal 칸마다 거른다:
#   두 달 각각 끄면 WIN 0, L<60(바로 출발) WIN 0, 연료 50% 미만 WIN 0, 연료 70~95% WIN이 있는 첫 L <= 600.
# 점수 = 연료 70~95% WIN이 있는 서로 다른 L 개수(출발 창 너비, step 단위).
import sys, json, numpy as np
from sim9m import run, GX, GY, PLANET

LSTEP = 6; LMAX = 660


def rand_layout(rng):
    while True:
        pa = [int(rng.uniform(330, 470)), int(rng.uniform(170, 480))]
        pb = [int(rng.uniform(690, 880)), int(rng.uniform(170, 480))]
        if np.hypot(pa[0]-pb[0], pa[1]-pb[1]) < 300: continue
        moons = []
        for c, p in enumerate((pa, pb)):
            R = int(rng.uniform(140, 200)); w = float(rng.uniform(0.3, 0.7)) * rng.choice([-1, 1])
            if p[0]-R < 20 or p[0]+R > 1132 or p[1]-R < 20 or p[1]+R > 628: break
            moons.append(dict(c=c, cls=int(rng.choice([1, 2])), R=R, w=round(w, 3), ph=round(float(rng.uniform(0, 2*np.pi)), 4)))
        if len(moons) < 2: continue
        r = abs(moons[0]['w']) / abs(moons[1]['w'])
        if 0.77 < r < 1.3: continue
        sy = int(rng.uniform(140, 520))
        return dict(ship=[80, sy], v0=[int(rng.uniform(50, 110)), int(rng.uniform(-20, 20))],
                    fuel=round(float(rng.choice([1.5, 1.75, 2.0])), 2),
                    planets=[dict(p=pa, cls=int(rng.choice([0, 1]))), dict(p=pb, cls=int(rng.choice([0, 1])))], moons=moons)


def grid(lay, lstep=6):
    ff = int(round(lay['fuel']*60)); lens = list(range(lstep, ff+1, lstep))
    if lens[-1] != ff: lens.append(ff)
    g = [(L, n) for L in range(0, LMAX, LSTEP) for n in lens]
    Lv = np.array([a for a, _ in g]); N = np.array([b for _, b in g])
    return Lv, Lv.copy(), Lv + N, np.minimum(N, ff)/ff


def score(lay, top=3):
    Lv, A, B, ratio = grid(lay)
    Ha = run(lay, Lv, A, B, raster=True)['H']
    H0 = run(lay, Lv, A, B, moon_on=[False, True], raster=True)['H'].any(0)
    H1 = run(lay, Lv, A, B, moon_on=[True, False], raster=True)['H'].any(0)
    ok = (ratio >= 0.7) & (ratio <= 0.95); out = []
    for a, gx in enumerate(GX):
        for b, gy in enumerate(GY):
            if H0[a, b] or H1[a, b]: continue
            if gx > 690 and gy > 540: continue
            if gx < 370 and gy < 110: continue
            if np.hypot(gx-lay['ship'][0], gy-lay['ship'][1]) < 200: continue
            bad = False
            for i, p in enumerate(lay['planets']):
                d = np.hypot(gx-p['p'][0], gy-p['p'][1])
                if d < PLANET[p['cls']][0]+60: bad = True
                m = lay['moons'][i]
                if abs(d - m['R']) < 45: bad = True
            if bad: continue
            w = Ha[:, a, b]
            if not w.any(): continue
            if (w & (Lv < 60)).any() or (w & (ratio < 0.5)).any(): continue
            wf = w & ok
            if not wf.any(): continue
            Lw = sorted(set(Lv[wf].tolist()))
            if Lw[0] > 600: continue
            out.append((len(Lw), int(wf.sum()), [int(gx), int(gy)], Lw[0], Lw[-1], sorted(set(Lv[w].tolist()))[:12]))
    out.sort(key=lambda o: (o[0], o[1]), reverse=True)
    return out[:top]


if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); fn = sys.argv[3] if len(sys.argv) > 3 else None
    rng = np.random.default_rng(seed)
    for k in range(cnt):
        lay = rand_layout(rng); s = score(lay)
        line = json.dumps(dict(seed=seed, k=k, lay=lay, top=s))
        if s:
            print(s[0][:5], flush=True)
            if fn:
                with open(fn, 'a') as fh: fh.write(line + '\n')
