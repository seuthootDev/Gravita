# T66 Goal 칸 찾기: 길이 N별 궤적(소행성 없음, 경로 L 무관) → 칸마다 닿는 N 집합(중심 거리 < 26 + Reach 18).
# 점수 = 가장 긴 연속 N 구간, 조건: N=0 안 닿음, 레일 끔(모든 N) 안 닿음. 출력 상위 칸 + 그 구간.
# python t66g.py "<lay>" [Fmax초] [xmin]
import sys, numpy as np, sim16 as S
lay = eval(sys.argv[1]); Fs = float(sys.argv[2]) if len(sys.argv) > 2 else 2.5; xmin = float(sys.argv[3]) if len(sys.argv) > 3 else 0
HOLD = len(sys.argv) > 4
F = int(round(Fs*60)); Ns = np.arange(0, F+1)
def paths(**kw):
    l2 = dict(lay, ast=[], G=None, fuel=Fs)
    o = S.run(l2, np.zeros(len(Ns), int), Ns, L=0, maxf=1500, trace=True, **kw)
    return np.array([t[0] for t in o['tr']]), np.array([t[1] for t in o['tr']])
X, Y = paths(); Xo, Yo = paths(rail_on=False)
best = []
for gx in range(60, 1100, 12):
    if gx < xmin: continue
    for gy in range(60, 600, 12):
        if any(np.hypot(gx-p['p'][0], gy-p['p'][1]) < S.PLANET[p['cls']][0] + 60 for p in lay['planets']): continue
        hit = (np.hypot(X-gx, Y-gy) < 44).any(0)
        if hit[0] or (np.hypot(Xo-gx, Yo-gy) < 44).any(): continue
        c = run = 0; s = e = 0
        for i, h in enumerate(hit):
            c = c+1 if h else 0
            if c > run: run = c; e = i; s = i-c+1
        if HOLD or not hit[-1]: best.append((run, gx, gy, s, e, bool(hit[-1])))
best.sort(reverse=True)
for b in best[:25]: print(b)
