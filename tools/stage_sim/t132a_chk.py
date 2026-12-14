import numpy as np, sim33, t132a_lay as T
A1s = list(range(0, 130, 10)); N1s = list(range(0, 20)); N2s = list(range(0, 73 ))
# 둘째 밀기 = 길 탑승 뒤 아무 때나 효과 같음 → 탑승 프레임 + 40에서 시작
def run(l, **kw):
    P = np.array([(a, n1, n2) for a in A1s for n1 in N1s for n2 in N2s])
    b = sim33.run(T.lay(), P[:, 0], P[:, 0] + P[:, 1], maxf=1000)['board_f']
    st = np.where(b >= 0, b + 40, 400)
    r = sim33.run(l, P[:, 0], P[:, 0] + P[:, 1], A2=st, B2=st + P[:, 2], maxf=1600, **kw)
    return P, r
for lab, l, kw in (('base', T.lay(G=T.G), {}), ('fire_off', T.lay(G=T.G, fire_item='ability_off'), {}), ('ice_off', T.lay(G=T.G, ice_item='ability_off'), {}),
                   ('noabil', T.lay(G=T.G), dict(ability_on=False)), ('refl_off', T.lay(G=T.G, refl=False), {}), ('rail_off', T.lay(G=T.G, rail=False), {}),
                   ('fire_grav_off', T.lay(G=T.G, fire_item='gravity_off'), {}), ('ice_grav_off', T.lay(G=T.G, ice_item='gravity_off'), {})):
    P, r = run(l, **kw); W = r['res'] == 1
    s = ''
    if W.any():
        s = 'N1 %d-%d N2 %d-%d' % (P[W, 1].min(), P[W, 1].max(), P[W, 2].min(), P[W, 2].max())
    print(lab, 'WIN', int(W.sum()), '/', len(P), s, 'fuel used %.2f-%.2f' % (r['used'][W].min(), r['used'][W].max()) if W.any() else '')
    if lab == 'base':
        for n1 in N1s:
            ws = P[W & (P[:, 1] == n1)]
            print('  N1 %2d' % n1, 'wins', len(ws), 'N2 %s' % (sorted(set(ws[:, 2]))[:1] + sorted(set(ws[:, 2]))[-1:] if len(ws) else '-'), 'A1', sorted(set(ws[:, 0])) if len(ws) else '')
