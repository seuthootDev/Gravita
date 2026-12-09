# T86 별 자리(두 번 밀기): L 120. 한 번 추진(N 0~NF) WIN 궤적은 별에서 DOUT 밖, 두 번(N1 + A2부터 연료 끝까지) WIN 궤적 중
#  별을 DIN 안으로 지나는 계획이 N1마다 A2 연속 ≥ AMIN프레임인 점. 사용: python t86star2.py  env T86, N1S(기본 "40,44,48,52")
import os, json, numpy as np
from sim19 import run
from t86g import with_L
lay = json.loads(os.environ['T86']); NF = int(round(lay['fuel']*60)); DIN = float(os.environ.get('DIN', 24)); DOUT = float(os.environ.get('DOUT', 44))
gx, gy = np.meshgrid(np.arange(420, 1580, 12), np.arange(60, 830, 12)); pts = np.stack([gx.ravel(), gy.ravel()], 1).astype(float)
ok = np.ones(len(pts), bool)
for p in lay['planets']:
    ok &= np.hypot(pts[:, 0] - p['p'][0], pts[:, 1] - p['p'][1]) > [40, 50, 62][p['cls']] + 45
ok &= np.hypot(pts[:, 0] - lay['G'][0], pts[:, 1] - lay['G'][1]) > 90


def dmin(N1, A2):
    a2 = np.where(A2 < 0, 5000, A2)
    o = run(with_L(lay, 120), np.zeros(len(N1), int), N1, A2=a2, B2=a2 + 900, L=0, maxf=900, trace=True)
    win = o['res'] == 1; fr = o['fr']; D = np.full((len(N1), len(pts)), 1e9)
    for k, (x, y, *_) in enumerate(o['tr']):
        al = (fr == 0) | (k < fr)
        if not al.any(): break
        idx = np.where(al & win)[0]
        if len(idx): D[idx] = np.minimum(D[idx], np.hypot(x[idx, None] - pts[None, :, 0], y[idx, None] - pts[None, :, 1]))
    return D, win


Ns = np.arange(0, NF + 1); D1, w1 = dmin(Ns, np.full(len(Ns), -1))
ok &= D1[w1].min(0) > DOUT
for n1 in [int(v) for v in os.environ.get('N1S', '40,44,48,52').split(',')]:
    A2 = np.arange(n1 + 6, 600, 3); D2, w2 = dmin(np.full(len(A2), n1), A2)
    hit = (D2 < DIN) & w2[:, None]
    r = np.zeros(len(pts), int); m = np.zeros(len(pts), int)
    for j in range(len(A2)):
        r = np.where(hit[j], r + 1, 0); m = np.maximum(m, r)
    m = np.where(ok, m*3, 0); top = np.argsort(-m)[:8]
    print('N1', n1, 'WIN', int(w2.sum()), [(int(pts[c, 0]), int(pts[c, 1]), int(m[c]), [int(A2[j]) for j in np.where(hit[:, c])[0][[0, -1]]] if m[c] else None) for c in top])
