# T147j 피날레 자리잡기: t147j_fin_*.json 후보를 돌리고 뒤집어 오른쪽 무대(X0..X1 × 70..690)에 놓고, 출구 A2 → Goal 직선(170~230px)과 막다른 출구 B2 자리를 고른다.
# 물리는 돌리기·뒤집기에 그대로라 다시 풀 필요 없음(마감 때 전체 시뮬로 확인). python t147j_place.py <in.json> ... → t147j_place.json
import sys, json, math, numpy as np, t147j_fin as f
X0, X1, Y0, Y1 = 1400., 2105., 62., 694.; RL = 100; R = np.random.default_rng(0); out = []
def tr(p, a, m): p = np.asarray(p, float).reshape(-1, 2)*[1, m]; c, s = math.cos(a), math.sin(a); return p @ np.array([[c, s], [-s, c]])
def ins(P, pad=0): return ((P[:, 0] >= X0 + pad) & (P[:, 0] <= X1 - pad) & (P[:, 1] >= Y0 + pad) & (P[:, 1] <= Y1 - pad)).all()
for file in sys.argv[1:]:
    for bi, b in enumerate(json.load(open(file))[:int(__import__('os').environ.get('NB', 99))]):
        if b['orig_ok'] or b['spread'] > 45: continue
        T = f.path(b, b['n'] + 5, E=b['E'])[2][:, :2]; P = np.array([q['p'] for q in b['pl']]); en = -RL*f.u(b['h0'])
        for m in (1, -1):
            for rot in range(0, 360, 5):
                a = math.radians(rot); t = tr(T, a, m); p = tr(P, a, m); e = tr([en], a, m); al = np.vstack([t, p - 40, p + 40, e]); lo, hi = al.min(0), al.max(0)
                if hi[0] - lo[0] > X1 - X0 or hi[1] - lo[1] > Y1 - Y0: continue
                he = m*b['he'] + rot; d = f.u(he); h0 = (m*b['h0'] + rot + 180) % 360 - 180
                for _ in range(60):
                    o = np.array([R.uniform(X0 - lo[0], X1 - hi[0]), R.uniform(Y0 - lo[1], Y1 - hi[1])]); tt = t + o; pp = p + o; ee = e[0] + o; best = None; E = np.array(tr([b['E']], a, m)[0]) + o
                    A = np.stack([R.uniform(X0, X1, 80), R.uniform(Y0, Y1, 80)], 1)
                    for a2 in A:
                        for D in (170, 210):
                            g = a2 + D*d
                            if not ins(np.array([a2, g])): continue
                            s = np.linspace(0, 1, 9)[:, None]*(g - a2) + a2; dp = np.hypot(*(s[:, None] - pp[None]).transpose(2, 0, 1)).min(); dt = np.hypot(*(g - tt).T).min(); da = min(np.hypot(*(a2 - tt).T).min(), np.hypot(*(a2 - ee)))
                            if dp < 165 or np.hypot(*(g - ee)) < 150 or dt < 75 or da < 70 or np.hypot(*(a2 - E)) < 120: continue
                            sc = .8*min(np.hypot(*(g - E)), 260)/260 + .5*min(np.hypot(*(a2 - E)), 350)/350 + min(dp, 230)/230 + min(dt, 120)/120 + min(da, 110)/110
                            if best is None or sc > best[0]: best = (sc, a2, g)
                    if best is None: continue
                    _, a2, g = best; B = []
                    for q in np.stack([R.uniform(X0, X1, 80), R.uniform(Y0, Y1, 80)], 1):   # B2: he 방향으로 곧 맵 밖, Goal에서 떨어짐
                        s = q + np.arange(0, 500, 20)[:, None]*d; k = np.where((s[:, 0] > 2160) | (s[:, 1] < 0) | (s[:, 1] > 756) | (s[:, 0] < X0 - 40))[0]; k = k[0] if len(k) else 99
                        if k > 11 or s[min(k, 24), 0] < X0: continue
                        c = min(np.hypot(*(s[:k+1] - g).T).min()/110, np.hypot(*(q - a2))/170, np.hypot(*(q - tt).T).min()/70, np.hypot(*(q - pp).T).min()/130, np.hypot(*(q - E))/110)
                        if c >= 1: B.append((c, q))
                    if not B: continue
                    b2 = max(B, key=lambda x: x[0])[1]; sc = best[0] + abs(b['turn'])/200 + .5*(math.cos(math.radians(h0)) + 1)/2 + .6*(ee[0] < 1600)
                    out.append(dict(score=round(float(sc), 3), src=(file, bi), v=b['v'], h0=round(h0, 1), he=round((he + 180) % 360 - 180, 1), turn=b['turn'], n=b['n'], m=m, A1=f.rd(ee), rail=[f.rd(ee), f.rd(ee/2 + (o)/2), f.rd(o)], pl=[dict(q, p=f.rd(pp[i]), spin=int(q['spin']*m), tail=round((m*q['tail'] + rot) % 360, 1)) for i, q in enumerate(b['pl'])], U2=f.rd(E), A2=f.rd(a2), G=f.rd(g), B2=f.rd(b2)))
out.sort(key=lambda x: -x['score']); n = {}; out = [x for x in out if n.setdefault(x['src'], 0) < 700 and not n.update({x['src']: n[x['src']] + 1})]; json.dump(out[:700], open('t147j_place.json', 'w')); print(len(out)); [print({k: v for k, v in o.items() if k not in ('pl', 'rail')}, [(q['p'], q['tail']) for q in o['pl']]) for o in out[:4]]
