# T102 피날레 블루 제트·Goal 탐색: 퍼즐 WIN 입력 표본(240)을 피날레 끝까지 흘려(Goal 없음) 궤적을 모으고(제트 켬·끔),
#  블루 행성(자리·방향·등급) 후보마다 "켬 궤적 최소 거리 ≤ 40" 비율이 높고 "끔"은 ≤ 0.3인 Goal 칸을 찾는다(제트가 마지막 밀기).
#  사용: python t102fs.py <초>
import sys, time, json, numpy as np, sim26 as S, t102f as F
rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
Ls = np.arange(0, 900, 12); As = np.arange(0, 101, 2); Ns = np.arange(0, 31)
Rp, _ = F.grid(F.PUZ, Ls, As, Ns); idx = np.argwhere(Rp.reshape(len(Ls), len(As), len(Ns)) == 1)
smp = idx[rng.choice(len(idx), 240, replace=False)]
SL = Ls[smp[:, 0]]; SA = As[smp[:, 1]]; SN = Ns[smp[:, 2]]
gx, gy = np.meshgrid(np.arange(1900, 2560, 20), np.arange(60, 860, 20)); GG = np.c_[gx.ravel(), gy.ravel()]


def traces(lay, **kw):
    X = []; Y = []; J = []
    for L in np.unique(SL):
        m = SL == L; o = S.run(lay, L + SA[m], L + SA[m] + SN[m], L=int(L), maxf=int(L) + 1500, trace=True, **kw)
        x = np.array([t[0] for t in o['tr']]); y = np.array([t[1] for t in o['tr']]); dead = np.where(o['fr'] > 0, o['fr'] - L, 10**6)
        al = np.arange(len(x))[:, None] < dead[None, :] - 1
        pad = lambda a: np.vstack([a, np.full((1500 - len(a), a.shape[1]), np.nan)])
        X.append(pad(np.where(al, x, np.nan))); Y.append(pad(np.where(al, y, np.nan))); J.append(o['jet_f'])
    return np.concatenate(X, 1)[::2], np.concatenate(Y, 1)[::2], np.concatenate(J)


def hits(X, Y, ok):
    h = np.zeros(len(GG))
    for g in np.where(ok)[0]: h[g] = np.mean(np.nanmin(np.hypot(X - GG[g, 0], Y - GG[g, 1]), axis=0) <= 40)
    return h


t0 = time.time(); best = []
while time.time() - t0 < float(sys.argv[1]):
    cls = int(rng.integers(0, 3)); bp = [float(rng.uniform(1900, 2400)), float(rng.uniform(150, 800))]; d = float(rng.uniform(-180, 180))
    f = dict(F.FIN, blue=dict(p=[round(bp[0]), round(bp[1])], dir=round(d, 1), cls=cls), G=[-999, -999])
    if np.hypot(bp[0] - f['out2'][0], bp[1] - f['out2'][1]) < S.PLANET[cls][0] + 60: continue
    lay = F.full(f); X, Y, jet = traces(lay)
    if np.mean(jet > 0) < 0.9: continue
    dmin = np.nanmin(np.hypot(X - bp[0], Y - bp[1]), axis=0)
    if np.mean(dmin >= S.PLANET[cls][0] + 25) < 0.95: continue
    ok = np.hypot(GG[:, 0] - f['out2'][0], GG[:, 1] - f['out2'][1]) >= 300
    for p in lay['planets']: ok &= np.hypot(GG[:, 0] - p['p'][0], GG[:, 1] - p['p'][1]) > S.PLANET[p['cls']][0] + 60
    hon = hits(X, Y, ok)
    if hon.max() < 0.9: continue
    X0, Y0, _ = traces(lay, jet_on=False); hoff = hits(X0, Y0, ok & (hon >= 0.9))
    sc = np.where((hon >= 0.9) & (hoff <= 0.3), hon, 0); g = int(np.argmax(sc))
    if sc[g] > 0: best.append((round(float(hon[g]), 3), 'off', round(float(hoff[g]), 2), round(float(np.mean(jet > 0)), 2), cls, [round(bp[0]), round(bp[1])], round(d, 1), GG[g].tolist()))
best.sort(key=lambda r: -r[0])
for r in best[:12]: print(r)
print('n', len(best))
