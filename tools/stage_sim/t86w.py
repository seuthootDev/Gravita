# T86 구간 2(바람 띠 = 길) 탐색: 구간 1 배치 A(env T86) 고정, 한 번 추진(출발과 동시 N) 계획만, L 120.
#  좋은 칸 = (진입 원 ≈ 2칸 원 팽창) 연속 N 덩어리 ≥ 30프레임 또는 꾹이 닿음, 방치·바람 끔(모든 N)은 안 닿음, 행성 170 밖, x ≥ 1000.
#  사용: python t86w.py <seed> <수>   env FUELS(기본 "1.4,1.6")
import os, sys, json, time, numpy as np
from t86b import vis, disk, BASE
from t86g import NX, NY, C, WB, with_L
from sim19 import run

if __name__ == '__main__':
    seed = int(sys.argv[1]); cnt = int(sys.argv[2]); rng = np.random.default_rng(seed); t0 = time.time()
    fuels = [float(v) for v in os.environ.get('FUELS', '1.4,1.6').split(',')]
    ref = run(dict(with_L(BASE, 120), G=None), [0], [84], L=0, maxf=900, trace=True)
    P = np.array([(t[0][0], t[1][0]) for t in ref['tr']])
    idx = [i for i in range(185, len(P)) if 1200 < P[i, 0] < 1540 and 120 < P[i, 1] < 600]
    for it in range(cnt):
        i = int(rng.choice(idx)); t = P[min(i + 1, len(P) - 1)] - P[i - 1]; head = np.degrees(np.arctan2(t[1], t[0]))
        fuel = float(rng.choice(fuels)); NF = int(round(fuel*60))
        w = dict(p=(round(P[i, 0] + rng.uniform(-40, 40)), round(P[i, 1] + rng.uniform(-40, 40))), size=(float(rng.choice([240, 300, 360, 420])), float(rng.choice([160, 200, 240]))),
                 ang=round(float(head + rng.choice([-1, 1])*rng.uniform(60, 150)), 1), acc=120.0)
        lay = dict(BASE, fuel=fuel, wind=[w]); Ns = np.arange(0, NF + 1); A2 = np.full(len(Ns), -1)
        V = disk(vis(lay, Ns, A2)); Vo = disk(vis(dict(lay, wind=[]), Ns, A2)).any(0)
        r = np.zeros(V.shape[1], int); m = np.zeros(V.shape[1], int)
        for j in range(len(Ns)):
            r = np.where(V[j], r + 1, 0); m = np.maximum(m, r)
        ok = ((m >= 30) | V[-1]) & ~V[0] & ~Vo
        out = []
        for c in np.where(ok)[0]:
            cx, cy = (c % NX)*C + 12, (c // NX)*C + 12
            if cx < 1000 or cy < 80 or cx > WB[2] - 60 or cy > WB[3] - 110: continue
            if min(np.hypot(cx - p['p'][0], cy - p['p'][1]) for p in lay['planets']) < 170: continue
            ns = np.where(V[:, c])[0]
            out.append((int(m[c]), cx, cy, int(ns.min()), int(ns.max())))
        if out:
            out.sort(reverse=True); print(out[:4], json.dumps(lay), flush=True)
    print('done', round(time.time() - t0), file=sys.stderr)
