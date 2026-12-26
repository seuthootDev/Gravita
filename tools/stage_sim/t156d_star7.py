# T156d 별(넷째 바퀴): 별 해법 = 밀기 둘 [L, A1, N1, g, N2] — 출발·밀기 1은 띠 넓은 기본 다발(L 띠 8), 늦은 밀기 2로 다발 밖 별에 들렀다 Goal.
# 별 자리 = 밀기 2 길에서 기본 해법 길과 가장 먼 점(STAR_R + 10 넘게). 다섯 축 띠(이김 & 별)를 잼. python t156d_star7.py → t156d_star7.json
import json, math, numpy as np, t156d_mv, t156d_g as g
o, l, S = json.load(open('t156d_m4.json'))[0]; T = g.tk(l); R_ = g.M.STAR_R; B0 = [58, 150, 29, 0, 0]; BD = np.arange(-9, 10)
zb = g.go(l, [[c] for c in B0], trace=True); fb = int(zb['fr'][0]); xb = np.array([t[0][0] for t in zb['tr']])[:fb]; yb = np.array([t[1][0] for t in zb['tr']])[:fb]
C = [(L, A, N, gg, N2) for L in (56, 58) for A in (144, 150) for N in (16, 20, 24, 29) for gg in range(0, 240, 6) for N2 in range(2, T - N + 1, 2)]
Cs = np.array(C).T; z = g.go(l, list(Cs), trace=True); win = z['res'] == 1; print('cands', len(C), 'wins', int(win.sum()), flush=True)
x = np.array([t[0] for t in z['tr']]); y = np.array([t[1] for t in z['tr']]); x[np.arange(len(x))[:, None] >= z['fr'][None]] = np.nan
ob = [p['p'] for p in l['planets']] + [t['p'] for t in l['turret']] + [l['O_'], l['G'], l['ship'], l['pulsar'][0]['p'], tuple(g.dep_c(l['turret'][0]))]
sp = []
for i in np.where(win)[0]:
    xs, ys = x[:, i], y[:, i]; ok = ~np.isnan(xs); d = np.full(len(xs), 0.)
    d[ok] = np.min(np.hypot(xs[ok, None] - xb[None], ys[ok, None] - yb[None]), 1)
    j = int(np.argmax(d))
    if d[j] < R_ + 12: continue
    p = (float(xs[j]), float(ys[j]))
    if not g.inb(p, 60) or min(math.dist(p, o_) for o_ in ob) < 75 or math.dist(p, l['GE_']['p']) < l['GE_']['r'] + 25: continue
    kb = int(np.argmin(np.hypot(xb - p[0], yb - p[1]))); bx, by = xb[kb], yb[kb]
    for dd_ in (R_ + 5, R_ + 12, R_ + 20):
        if dd_ >= d[j]: continue
        f_ = dd_/d[j]; sp.append((dd_, (float(bx + f_*(p[0] - bx)), float(by + f_*(p[1] - by))), list(map(int, C[i]))))
print('spots', len(sp), flush=True)
def run(h):
    if not h[9]: return 0
    a = b = 9
    while a > 0 and h[a-1]: a -= 1
    while b < 18 and h[b+1]: b += 1
    return b - a + 1
out = []; rng = np.random.default_rng(1)
for d, p, s in [sp[k] for k in rng.permutation(len(sp))[:500]]:
    p = (round(p[0] + (R_ - 12)*0, 1), round(p[1], 1)); l2 = dict(l, star=p); P = []
    for k in range(5):
        for dd in BD:
            u = list(s); u[k] = (u[k] + dd) % g.PER if k == 0 else max(u[k] + dd, 0 if k in (1, 3) else 1); P.append(u)
    q = g.go(l2, [np.array(c) for c in np.array(P).T]); h = ((q['res'] == 1) & q['got']).reshape(5, 19); b = [run(h[k]) for k in range(5)]
    if len(out) < 1 and rng.random() < .05: print("dbg", b, p, s, int(q["res"][9]), bool(q["got"][9]), flush=True)
    if min(b) >= 3: out.append((min(b), b, p, s, round(d, 1))); print(out[-1], flush=True)
out.sort(key=lambda t: -t[0]); json.dump(out, open('t156d_star7.json', 'w')); print('best', out[:3])
