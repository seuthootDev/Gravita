# T132i 배치 2: 틀 상자 무작위(폭풍 왼쪽 가운데 · 위 상자 얼음 + 급유선 · 아래 상자 화염 + 요정 · 가운데 FRB · 오른쪽 행성 L) + 생존 거르기
# python t132i_s2.py <seed> <secs> → t132i_s2_<seed>.json
import sys, json, time, numpy as np, t132i_s as S
S.REQ_CRASH = True
from t132i_s import U, trace, per, inside
def gen(r):
    y0 = U(r, 340, 416); v = U(r, 160, 260); F = round(U(r, 0.4, 0.85), 2)
    l = dict(ship=(90.0, y0), v0=(v, 0.0), wb=(0, 0, 1600, 756), fuel=F, margin=160.0, vmax=600.0,
             geo=[dict(p=(U(r, 260, 400), y0 + U(r, -15, 15)), r=round(U(r, 45, 90), 1), flip=round(U(r, 1.0, 1.8), 2), phase=0.0)])
    pI = (U(r, 450, 820), U(r, 40, 300)); pF = (U(r, 450, 820), U(r, 456, 716)); pS = (U(r, 760, 1120), U(r, 480, 716))
    pR = (U(r, 780, 1100), U(r, 260, 500)); pL = (U(r, 1100, 1380), U(r, 260, 500))
    if np.hypot(pS[0] - pF[0], pS[1] - pF[1]) < 170 or np.hypot(pR[0] - pL[0], pR[1] - pL[1]) < 250 or np.hypot(pS[0] - pR[0], pS[1] - pR[1]) < 160: return None
    l['planets'] = [dict(p=pI, cls=0, ab='ice'), dict(p=pF, cls=0, ab='fire'), dict(p=pS, cls=1, ab='sprite', fan=round(U(r, 150, 290), 1)),
                    dict(p=pR, cls=0, ab='frb', phase=round(U(r, 0, 3), 2)), dict(p=pL, cls=2)]
    tp = (U(r, 600, 1200), U(r, 25, 60)); aim = U(r, 95, 175) if tp[0] > pI[0] else U(r, 5, 85)
    l['turret'] = [dict(kind='tanker', p=tp, aim=round(aim, 2), reach=round(U(r, 200, 420), 1), period=300, phase=0.0)]
    P = per(l); nm = int(F*60); fx = pR[0]; up = []; dn = []
    for L in range(0, P, 8):
        for N1 in (0, nm//2, nm):
            q, xy = trace(l, L, N1, maxf=900)
            far = len(xy) and xy[:, 0].max() > fx - 150 and q['res'][0] != 2 or (len(xy) > 0 and xy[:, 0].max() > fx + 100)
            if not far: continue
            if q['frost_f'][0] > 0 and q['sprite_f'][0] == 0: up.append((L, N1))
            if q['sprite_f'][0] > 0 and q['frost_f'][0] == 0: dn.append((L, N1))
    if not up or not dn: return None
    Lu, N1u = up[r.integers(len(up))]; okp = []
    for ph in np.arange(0, 5, 0.05):
        l['turret'][0]['phase'] = round(float(ph), 2)
        if trace(l, Lu, N1u, maxf=900)[0]['cap_n'][0] > 0: okp.append(float(ph))
    if not okp: return None
    l['turret'][0]['phase'] = round(okp[len(okp)//2], 2); l['_up'] = (int(Lu), int(N1u)); l['_dn'] = [list(map(int, x)) for x in dn]
    return l
if __name__ == '__main__':
    seed = int(sys.argv[1]); secs = float(sys.argv[2]); r = np.random.default_rng(seed); t0 = time.time(); best = []; st = dict(tries=0, gen=0, goal=0, ev=0)
    while time.time() - t0 < secs:
        st['tries'] += 1; l = gen(r)
        if not l: continue
        st['gen'] += 1; l = S.place_goal(r, l, 'up' if st['gen'] % 2 else 'dn')
        if not l: continue
        st['goal'] += 1; s = S.evals(l)
        if not s: continue
        st['ev'] += 1
        if s['score2'] > 0:
            print({k: s[k] for k in ('score2', 'W', 'gup', 'gdn', 'gnone', 'nA2', 'top', 'Lw', 'fuel_ok')}, flush=True)
            best.append((s, l)); best.sort(key=lambda o: -o[0]['score2']); json.dump(best[:15], open(f't132i_s2_{seed}.json', 'w'), default=float)
    print(st, 'sec', round(time.time() - t0))
