# T66 배치 무작위 탐색: 레일 고정(인자), 행성 위치·등급·v0 무작위 → t66g식 Goal 칸 점수(중간 길이 구간, 꾹 안 닿음).
# python t66s.py <seed> <개수> "<rail pts>" [Fs] [xmin]
import sys, numpy as np, sim16 as S
seed, cnt = int(sys.argv[1]), int(sys.argv[2]); pts = eval(sys.argv[3])
Fs = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0; xmin = float(sys.argv[5]) if len(sys.argv) > 5 else 470
rng = np.random.default_rng(seed); F = int(round(Fs*60)); Ns = np.arange(0, F+1)
def paths(lay, **kw):
    o = S.run(dict(lay, ast=[], G=None, fuel=Fs), np.zeros(len(Ns), int), Ns, L=0, maxf=1200, trace=True, **kw)
    return np.array([t[0] for t in o['tr']]), np.array([t[1] for t in o['tr']])
def score(lay):
    X, Y = paths(lay); Xo, Yo = paths(lay, rail_on=False); best = (0,)
    for gx in range(int(xmin), 1100, 16):
        for gy in range(60, 600, 16):
            if any(np.hypot(gx-p['p'][0], gy-p['p'][1]) < S.PLANET[p['cls']][0] + 60 for p in lay['planets']): continue
            hit = (np.hypot(X-gx, Y-gy) < 44).any(0)
            if hit[0] or hit[-1] or (np.hypot(Xo-gx, Yo-gy) < 44).any(): continue
            c = run = 0
            for i, h in enumerate(hit):
                c = c+1 if h else 0
                if c > run: run = c; e = i
            if run > best[0]: best = (run, gx, gy, e-run+1, e)
    return best
for k in range(cnt):
    cls = int(rng.integers(0, 3)); px = float(rng.uniform(450, 1000)); py = float(rng.uniform(420, 640)); v0 = float(rng.choice([200, 240, 280]))
    lay = dict(ship=(100, 470), v0=(v0, 0), fuel=2.0, rail=[dict(pts=pts)], planets=[dict(p=(round(px), round(py)), cls=cls)])
    b = score(lay)
    if b[0] >= 25: print(b, 'v0', v0, 'planet', lay['planets'][0], flush=True)
