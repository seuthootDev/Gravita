# T132i 배치 7: 위 갈래만 먼저(폭풍·얼음·급유선·FRB·행성 L·Goal, 화염·요정은 맵 밖 멀리) — 위 갈래 띠 두께 최대. python t132i_s7.py <seed> <secs>
import sys, json, time, numpy as np, sim33, t132i_s as S, t132i_s3 as S3, t132i_s6 as S6
from t132i_s import U, per
FAR = [dict(p=(5000.0, 5000.0), cls=0, ab='fire'), dict(p=(5000.0, 6000.0), cls=1, ab='sprite', fan=180.0)]
def gen(r):
    y0 = U(r, 340, 416); v = U(r, 150, 260); F = round(U(r, 0.2, 0.5), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, 1600, 756), fuel=F, margin=160.0, vmax=600.0,
             geo=[dict(p=(U(r, 260, 400), y0 + U(r, -15, 15)), r=round(U(r, 45, 90), 1), flip=round(U(r, 1.0, 1.8), 2), phase=0.0)])
    yL = U(r, 330, 430); pL = (U(r, 1180, 1330), yL); G = (U(r, 1470, 1540), yL + U(r, -60, 60)); pR = (U(r, 820, 1020), yL + U(r, -60, 60))
    pI = (U(r, 450, 900), U(r, 40, 300))
    if np.hypot(pI[0] - pR[0], pI[1] - pR[1]) < 150: return None
    l['planets'] = [dict(p=pI, cls=0, ab='ice')] + [dict(f) for f in FAR] + [dict(p=pR, cls=0, ab='frb', phase=round(U(r, 0, 3), 2)), dict(p=pL, cls=2)]
    tp = (U(r, 550, 1250), U(r, 25, 60)); aim = U(r, 95, 175) if tp[0] > pI[0] else U(r, 5, 85)
    l['turret'] = [dict(kind='tanker', p=tp, aim=round(aim, 2), reach=round(U(r, 200, 450), 1), period=300, phase=round(U(r, 0, 5), 2))]; l['G'] = G
    return l
def evals(l):
    P = per(l)
    if any(sim33.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1 for L in range(0, P, 3)): return None
    ax, res, used, br, _ = S3.lattice(l, S6.ST, A=S6.AW); W = res == 1
    if W.sum() < 10: return None
    up = W & ((br & 1) == 1); upc = W & ((br & 5) == 5)
    s = dict(W=int(W.sum()), du=S6.depth(up), duc=S6.depth(upc), Lw=round(float(up.any(axis=(1, 2)).mean()), 3), hold=round(float(W[..., -1].sum()/W.sum()), 3),
             fuel_ok=round(float((W & (used <= 0.9)).sum()/W.sum()), 3))
    s['score'] = (s['duc'] + 0.3*s['du']) * min(1.0, 1.6 - s['Lw']) * s['fuel_ok']
    return s
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        s = evals(l)
        if not s: continue
        st['ev'] += 1
        if s['score'] > 3:
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't132i_s7_{seed}.json', 'w'), default=float)
    print(st, 'sec', round(time.time() - t0))
