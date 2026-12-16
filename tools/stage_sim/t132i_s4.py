# T132i 배치 4: 행성 L 렌즈 — L 뒤(오른쪽) Goal, 위 갈래는 L 위로·아래 갈래는 L 아래로 휘어 Goal. 밀기 둘(N1 출발과 함께, 밀기 2는 A2 ≥ 200 갈래 뒤)
# python t132i_s4.py <seed> <secs> → t132i_s4_<seed>.json
import sys, json, time, numpy as np, t132i_s as S
from t132i_s import U, trace, per
A2W = (200, 700)
def gen(r):
    y0 = U(r, 340, 416); v = U(r, 150, 260); F = round(U(r, 0.4, 0.85), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, 1600, 756), fuel=F, margin=160.0, vmax=600.0,
             geo=[dict(p=(U(r, 260, 400), y0 + U(r, -15, 15)), r=round(U(r, 45, 90), 1), flip=round(U(r, 1.0, 1.8), 2), phase=0.0)])
    yL = U(r, 330, 430); pL = (U(r, 1180, 1330), yL); G = (U(r, 1470, 1540), yL + U(r, -60, 60))
    pR = (U(r, 820, 1020), yL + U(r, -60, 60))
    pI = (U(r, 450, 860), U(r, 40, 290)); pF = (U(r, 450, 860), U(r, 466, 716)); pS = (U(r, 720, 1100), U(r, 500, 716))
    if np.hypot(pS[0] - pF[0], pS[1] - pF[1]) < 170 or np.hypot(pS[0] - pR[0], pS[1] - pR[1]) < 170 or np.hypot(pI[0] - pR[0], pI[1] - pR[1]) < 150: return None
    l['planets'] = [dict(p=pI, cls=0, ab='ice'), dict(p=pF, cls=0, ab='fire'), dict(p=pS, cls=1, ab='sprite', fan=round(U(r, 140, 300), 1)),
                    dict(p=pR, cls=0, ab='frb', phase=round(U(r, 0, 3), 2)), dict(p=pL, cls=2)]
    tp = (U(r, 600, 1200), U(r, 25, 60)); aim = U(r, 95, 175) if tp[0] > pI[0] else U(r, 5, 85)
    l['turret'] = [dict(kind='tanker', p=tp, aim=round(aim, 2), reach=round(U(r, 200, 420), 1), period=300, phase=0.0)]; l['G'] = G
    P = per(l); nm = int(F*60); up = []; dn = 0
    for L in range(0, P, 8):
        for N1 in (0, nm//2, nm):
            q, xy = trace(l, L, N1, maxf=900)
            if not len(xy) or xy[:, 0].max() < pR[0] + 100: continue
            if q['frost_f'][0] > 0 and q['sprite_f'][0] == 0: up.append((L, N1))
            if q['sprite_f'][0] > 0 and q['frost_f'][0] == 0: dn += 1
    if not up or not dn: return None
    Lu, N1u = up[r.integers(len(up))]; okp = []
    for ph in np.arange(0, 5, 0.05):
        l['turret'][0]['phase'] = round(float(ph), 2)
        if trace(l, Lu, N1u, maxf=900)[0]['cap_n'][0] > 0: okp.append(float(ph))
    if not okp: return None
    l['turret'][0]['phase'] = round(okp[len(okp)//2], 2); return l
def evals(l, st=(9, 4, 16, 4)):
    ax, res, used, br = S.lattice(l, st, A2=A2W); W = res == 1
    if W.sum() < 20: return None
    G = W & ~W[..., :1] & ~W[..., -1:]; up = (br & 1) == 1; dn = (br & 3) == 2; cap = (br & 4) == 4; LN = W.any(axis=(2, 3))
    s = dict(W=int(W.sum()), G=int(G.sum()), gcap=int((G & up & cap).sum()), gup=int((G & up).sum()), gdn=int((G & dn).sum()), gnone=int((G & ~up & ~dn).sum()))
    s['n2free'] = round(float(W[..., 0].any(axis=2).sum()/max(LN.sum(), 1)), 3); s['hold'] = round(float(W[..., -1].any(axis=2).sum()/max(LN.sum(), 1)), 3)
    s['Lw'] = round(float(G.any(axis=(1, 2, 3)).mean()), 3); s['fuel_ok'] = round(float((G & (used <= 0.9)).sum()/max(G.sum(), 1)), 3)
    s['idle'] = sum(int(S.sim33.run(l, [L], [L], L=L, maxf=L + 1500)['res'][0] == 1) for L in range(0, per(l), 6))
    s['score'] = float(min(s['gcap'], s['gdn']) * (1 - s['gnone']/max(1, s['G'])) * max(0.05, 1 - 4*max(0, s['Lw'] - 0.6)) * (0 if s['idle'] else 1) * (1 - s['n2free'])**2 * (1 - s['hold'])**2 * s['fuel_ok'])
    return s
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; s = evals(l)
        if not s: continue
        st['ev'] += 1
        if s['G'] > 0: print({k: s[k] for k in ('score', 'W', 'G', 'gup', 'gcap', 'gdn', 'gnone', 'n2free', 'hold', 'Lw', 'fuel_ok', 'idle')}, flush=True)
        if s['score'] > 0:
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score']); json.dump(best[:15], open(f't132i_s4_{seed}.json', 'w'), default=float)
    print(st, 'sec', round(time.time() - t0))
