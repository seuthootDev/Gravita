import json, math, numpy as np, sim42
o, l, S = json.load(open('t152h_b7.json'))[0]; SP = (1036., 252.); l = dict(l, star=SP)
def ab(s): L, a, n, gp, m = s; return L, [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def run(m, s, **kw): L, t = ab(s); return sim42.run(m, [t[0]], [t[1]], A2=[t[2]], B2=[t[3]], L=L, maxf=L + 1400, **kw)
R = [757, 13, 18, 52, 40]; q = run(l, R, trace=True); P = np.array([[t[0][0], t[1][0]] for t in q['tr']]); print('R', q['res'], q['fr'], len(P))
M = np.array(l['planets'][1]['p']); MR = sim42.PLANET[1][1] if hasattr(sim42, 'PLANET') else 65; print('M r', sim42.PLANET[1])
BASE = [[1956, 13, 18, 52, 40], [1956, 6, 18, 66, 40]]; IT = [2628, 107, 21, 216, 28]
out = []
for k in range(757 + 125, 757 + 200, 5):
    pt = P[k - 757]; d = M - pt; dist = np.hypot(*d); u = d / dist; drift = 12 * k / 60; p0 = pt - u * drift; ln = drift + dist - 52
    if not (0 < p0[0] < 1600 and 0 < p0[1] < 756): continue
    cap = [dict(p=tuple(p0), ang=math.degrees(math.atan2(u[1], u[0])), speed=12.0, len=float(ln))]
    r = run(dict(l, rescue=cap), R); bs = [run(dict(l, rescue=cap), b) for b in BASE]
    out.append((k - 757, p0.round(1).tolist(), round(cap[0]['ang'], 1), round(ln, 1), round(ln / 12, 1), int(r['res'][0]), bool(r['resc'][0]), [(int(x['res'][0]), bool(x['resc'][0]), int(x['tow_f'][0])) for x in bs])); print(out[-1], flush=True)
