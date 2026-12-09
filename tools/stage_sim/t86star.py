# T86 별 자리: L 120, 한 번 추진 N 0~NF 궤적에서 별(먹는 거리 34)을 지나는 N 집합이 연속 [a, b](폭 ≥ WMIN)이고 기본 N(BASEN)은 안 지나는 점.
#  사용: python t86star.py   env T86, BASEN(기본 80), WMIN(기본 4)
import os, json, numpy as np
from sim19 import run
from t86g import with_L
lay = json.loads(os.environ['T86']); NF = int(round(lay['fuel']*60)); Ns = np.arange(0, NF + 1); BN = int(os.environ.get('BASEN', 80))
o = run(dict(with_L(lay, 120)), np.zeros(len(Ns), int), Ns, L=0, maxf=900, trace=True)
win = o['res'] == 1; fr = o['fr']
T = np.array([(t[0], t[1]) for t in o['tr']])  # [k, 2, N]
gx, gy = np.meshgrid(np.arange(500, 1580, 12), np.arange(60, 820, 12)); pts = np.stack([gx.ravel(), gy.ravel()], 1)
best = []
for (px, py) in pts:
    if min(np.hypot(px - p['p'][0], py - p['p'][1]) - [40, 50, 62][p['cls']] for p in lay['planets']) < 40: continue
    if np.hypot(px - lay['G'][0], py - lay['G'][1]) < 90: continue
    d = np.hypot(T[:, 0, :] - px, T[:, 1, :] - py)
    k = np.arange(len(T))[:, None]; alive = k < np.where(fr > 0, fr, 10**6)[None, :]
    dm = np.where(alive, d, 1e9).min(0); hit = (dm < 34) & win
    ns = np.where(hit)[0]
    if len(ns) and (dm[hit].max() > float(os.environ.get('DIN', 26)) or np.append(dm[win & ~hit], 1e9).min() < float(os.environ.get('DOUT', 42))): continue
    if len(ns) < int(os.environ.get('WMIN', 4)) or hit[BN] or hit[NF]: continue
    if ns.max() - ns.min() + 1 != len(ns): continue
    best.append((len(ns), int(px), int(py), int(ns.min()), int(ns.max())))
best.sort(reverse=True)
for b in best[:25]: print(b)
