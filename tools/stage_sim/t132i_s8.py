# T132i 배치 8: 가운데 줄 대칭 — 폭풍·FRB·행성 L·Goal은 축 위, 아래 = 화염 S + 붉은 요정 M, 위 = 얼음 M(요정 거울 자리) + 급유선. 밀기 하나.
# python t132i_s8.py <seed> <secs> → t132i_s8_<seed>.json
import sys, json, time, numpy as np, sim33, t132i_s as S, t132i_s3 as S3, t132i_s6 as S6
from t132i_s import U, per
def gen(r):
    y0 = U(r, 360, 396); v = U(r, 150, 260); F = round(U(r, 0.2, 0.5), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, 1600, 756), fuel=F, margin=160.0, vmax=600.0,
             geo=[dict(p=(U(r, 260, 400), y0), r=round(U(r, 45, 90), 1), flip=round(U(r, 1.0, 1.8), 2), phase=0.0)])
    xL = U(r, 1150, 1330); G = (U(r, 1460, 1540), y0); xR = U(r, 820, 1020)
    dyS = U(r, 180, 330); xS = U(r, 650, 1100); fan = U(r, 120, 240)
    pF = (U(r, 450, 850), y0 + U(r, 120, 320))
    if pF[1] > 716 or y0 - dyS < 40 or y0 + dyS > 716 or abs(xS - xR) < 120 and dyS < 200 or np.hypot(pF[0] - xS, pF[1] - y0 - dyS) < 170: return None
    l['planets'] = [dict(p=(xS, y0 - dyS), cls=1, ab='ice'), dict(p=pF, cls=0, ab='fire'), dict(p=(xS, y0 + dyS), cls=1, ab='sprite', fan=round(fan, 1)),
                    dict(p=(xR, y0), cls=0, ab='frb', phase=round(U(r, 0, 3), 2)), dict(p=(xL, y0), cls=2)]
    tp = (U(r, 550, 1250), U(r, 25, 60)); aim = U(r, 60, 150)
    l['turret'] = [dict(kind='tanker', p=tp, aim=round(aim, 2), reach=round(U(r, 200, 450), 1), period=300, phase=round(U(r, 0, 5), 2))]; l['G'] = G
    return l
def evals(l):
    P = per(l)
    if any(sim33.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1 for L in range(0, P, 3)): return None
    ax, res, used, br, _ = S3.lattice(l, S6.ST, A=S6.AW); W = res == 1
    if W.sum() < 10: return None
    up = W & ((br & 1) == 1); upc = W & ((br & 5) == 5); dn = W & ((br & 3) == 2)
    s = dict(W=int(W.sum()), du=S6.depth(up), duc=S6.depth(upc), dd=S6.depth(dn), cap=int(upc.sum()), Lw=round(float(W.any(axis=(1, 2)).mean()), 3),
             hold=round(float(W[..., -1].sum()/W.sum()), 3), fuel_ok=round(float((W & (used <= 0.9)).sum()/W.sum()), 3))
    s['score'] = min(s['du'] + 0.5*s['duc'], s['dd']) * min(1.0, 1.6 - s['Lw']) * s['fuel_ok']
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
            print(s, flush=True); best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't132i_s8_{seed}.json', 'w'), default=float)
    print(st, 'sec', round(time.time() - t0))
