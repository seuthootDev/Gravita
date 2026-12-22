# T152c: 구조는 두고 Goal만 다시 놓음 — 밀기 2(급유받은 탱크를 끝까지) 뒤 길 위, 밀기 2·급유·극저온탄·한 번 꾹 없는 길에서 떨어진 자리.
# python t152c_reg.py [save] — t152c_c.json의 배치를 쓰고, 고른 Goal·해법을 출력(save면 t152c_c.json에 씀).
import sys, json, time, math, numpy as np, t152c_g as g
o, l, S = json.load(open('t152c_c.json'))[0]; l = dict(l); l.pop('G', None); l['fuel'] = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != 'save' else l['fuel']; t = g.tk(l); t0 = time.time(); V_ = np.array
L0, a0, n0 = 144, 24, min(8, t)
d_ = np.arange(-9, 10, 3); dg = np.arange(-12, 13, 3)
ob = [p['p'] for p in l['planets']] + [l['refl'][0]['p']] + [q['p'] for q in l['turret']]
def tr(l_, P, nf=False):
    o_ = g.F.M.SPRITE_FUEL
    if nf: g.F.M.SPRITE_FUEL = 0.0
    try: q = g.go(l_, list(P), trace=True)
    finally: g.F.M.SPRITE_FUEL = o_
    x = V_([a[0] for a in q['tr']]); y = V_([a[1] for a in q['tr']]); fr = np.arange(len(x))[:, None]; m = fr < np.where(q['res'] > 0, q['fr'], 9999)[None]
    return np.where(m, x, 1e9), np.where(m, y, 1e9)
def near(XY, pts): x, y = XY; return V_([(np.hypot(x - px, y - py).min(0) < 26).mean() for px, py in pts])
best = []
for gp in range(60, 340, 8):
    for n2 in (t + 20,):
        S0 = [L0, a0, n0, gp, n2]; q, T = g.xy(l, S0); e = len(T) if q['res'][0] == 0 else int(q['fr'][0]); b2 = a0 + n0 + gp + t
        js = [j for j in range(b2 + 20, e - 2, 3) if g.inb(T[j], 60) and all(math.dist(T[j, :2], p) > 105 for p in ob)]
        if not js: continue
        pts = [tuple(T[j, :2]) for j in js]
        P = V_([(L0 + a, a0 + b, n0, gp - b + c, n2) for a in d_ for b in d_ for c in dg]).T
        P0 = P.copy(); P0[4] = 0; P1 = P.copy(); P1[1] = 0; P1[2] = 3*t; P1[4] = 0
        g0 = near(tr(l, P), pts); bad = np.max([near(tr(l, P0), pts), near(tr(g.rm(l, ('turret', 0)), P), pts), near(tr(l, P, True), pts), near(tr(l, P1), pts)], 0)
        v = g0 - 4*bad; j = int(np.argmax(v)); best.append((round(float(v[j]), 3), round(float(g0[j]), 3), round(float(bad[j]), 3), gp, n2, tuple(round(float(c), 1) for c in pts[j])))
    if time.time() - t0 > 250: break
best.sort(reverse=True); [print(b) for b in best[:8]]
if 'save' in sys.argv and best:
    b = best[0]; l['G'] = b[5]; json.dump([[o, l, [L0, a0, n0, b[3], b[4]]]], open('t152c_c.json', 'w')); print('saved G', b[5])
