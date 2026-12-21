import json, sys, numpy as np, sim40, t147c_g as S
l = json.load(open(sys.argv[1])); c = l['_c']; L, A, N1, G, N2 = c; print(c, 'fuel', l['fuel'], int(l['fuel']*60))
def r1(L, A, N1, G, N2, v=None):
    q = sim40.run(v or l, [L+A], [L+A+N1], A2=[L+A+N1+G], B2=[L+A+N1+G+N2], L=L, maxf=L+S.MAXF); return int(q['res'][0]), int(q['lock_f'][0]), round(float(q['fuel'][0]),3)
print('base', r1(*c))
st = S.variant(l, 'stgf_off')
for nm, k, rng in (('L', 0, range(L-30, L+31, 4)), ('A', 1, range(A-30, A+31, 4)), ('N1', 2, range(0, 46, 3)), ('G', 3, range(0, 130, 8)), ('N2', 4, range(0, 46, 3))):
    out = []
    for x in rng: cc = list(c); cc[k] = x % S.PER if k == 0 else x; out.append((x, r1(*cc)[0], r1(*cc, v=st)[0]))
    print(nm, ' '.join(f'{x}:{a}/{b}' for x, a, b in out))
