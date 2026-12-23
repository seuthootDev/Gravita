import json, numpy as np, sim42
o, l, S = json.load(open('t152h_b7s.json'))[0]; SP = (1036., 252.); l = dict(l, star=SP)
def ab(s): L, a, n, gp, m = s; return L, [L+a, L+a+n, L+a+n+gp, L+a+n+gp+m]
def ok(m, s):
    L, t = ab(s)
    if min(s) < 0: return False
    q = sim42.run(m, [t[0]], [t[1]], A2=[t[2]], B2=[t[3]], L=L, maxf=L + 1400); return bool(q['res'][0] == 1 and q['resc'][0])
for R, k, p0, ang, ln, sec in json.load(open('_t152h_cap6.json')):
    if R[0] != 1692 or k not in (274, 280, 286, 292, 298, 304, 316, 322): continue
    m = dict(l, rescue=[dict(p=tuple(p0), ang=ang, speed=12.0, len=ln)]); B = []
    for i in range(5):
        h = [ok(m, [x + (d if j == i else 0) - (d if (j == 3 and i in (1, 2)) else 0) for j, x in enumerate(R)]) for d in range(-9, 10)]
        a = b = 9
        while h[9] and a > 0 and h[a-1]: a -= 1
        while h[9] and b < 18 and h[b+1]: b += 1
        B.append(b - a + 1 if h[9] else 0)
    print(k, p0, ang, ln, sec, B, flush=True)
