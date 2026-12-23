# T152h 구조 캡슐 12 (박자 당긴 배치 t152h_b7s): 구조 입력(다른 튼튼한 칸) 길 위, 밀기 끝난 뒤 자리 → 천체 쪽으로 표류(끝 = 표면).
# 저장 해법(기본·별·아이템, 조작 ±8 흔듦)이 같은 frame에 캡슐에서 CLR px 안에 들지 않아야 함.
import json, math, itertools, numpy as np, sim42
o, l, S = json.load(open('t152h_b7s.json'))[0]; SP = (1036., 252.); l = dict(l, star=SP); CLR = 25.0
def ab(s): L, a, n, gp, m = s; return L, [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def run(m, s, **kw): L, t = ab(s); return sim42.run(m, [t[0]], [t[1]], A2=[t[2]], B2=[t[3]], L=L, maxf=L + 1400, **kw)
def tr(m, s): q = run(m, s, trace=True); P = np.array([[t[0][0], t[1][0]] for t in q['tr']])[:int(q['fr'][0]) - s[0] + 1]; return s[0], P
IT = json.loads(json.dumps(l)); IT['planets'][1]['item'] = 'gravity_down'
SAV = [([200, 13, 18, 52, 40], l), ([200, 6, 18, 66, 40], l), ([872, 107, 21, 216, 28], IT)]
K = []
for s, m in SAV:
    for k in range(5):
        for d in (-8, -4, 0, 4, 8):
            p = list(s); p[k] += d
            if min(p) >= 0: K.append(tr(m, p))
BODY = [(np.array(p['p']), 50 if p['cls'] == 1 else 25) for p in l['planets']]  # 표면 근사(M = 50, S급 = 25)
import t152c_g as g, t152h_g as h
V = np.concatenate([g.wins(X, h.Wn(l, X)[0]) for sd in (3, 7, 11) for X in [h.X_(l, m=1000, seed=sd, step=6)]]); V = V[V[:, 0] < 1800]; V = V[np.argsort(V[:, 0])]
BB = [(min(g.bands(l, v.tolist())), v.tolist()) for v in V[(V[:, 0] < 150) | (V[:, 0] > 260)]]; BB.sort(key=lambda t: -t[0]); print('best bands', BB[:10], flush=True)
RC = [v for m_, v in BB[:12] if m_ >= 3]
out = []; cnt = dict(win=0, geo=0, clr=0, resc=0)
for R in RC:
    q = run(l, R)
    if q['res'][0] != 1: continue
    cnt['win'] += 1
    L0, P = tr(l, R); pe = 4
    for k in range(pe, len(P) - 30, 6):
        pt = P[k]; fa = L0 + k
        for c, rad in BODY:
            d = c - pt; dist = float(np.hypot(*d)); u = d / dist; p0 = pt - u*12*fa/60; ln = 12*fa/60 + dist - rad - 4
            if not (20 < p0[0] < 1580 and 20 < p0[1] < 736) or ln/12 < 8: continue
            ok = True; cnt['geo'] += 1
            for Ls, Q in K:
                f = Ls + np.arange(len(Q)); alive = 12*f/60 < ln; cp = p0 + np.outer(12*f/60, u)
                if alive.any() and np.min(np.hypot(*(Q[alive] - cp[alive]).T)) < CLR: ok = False; break
            if not ok: continue
            cnt['clr'] += 1
            cap = [dict(p=tuple(p0), ang=math.degrees(math.atan2(u[1], u[0])), speed=12.0, len=float(ln))]
            r = run(dict(l, rescue=cap), R)
            if r['res'][0] == 1 and r['resc'][0]:
                out.append((R, k, [round(float(x), 1) for x in p0], round(cap[0]['ang'], 1), round(ln, 1), round(ln/12, 1))); print(out[-1], flush=True)
    if len(out) > 20: break
json.dump(out, open('_t152h_cap6.json', 'w')); print('n', len(out), cnt)
