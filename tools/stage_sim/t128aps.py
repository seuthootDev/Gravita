# T128a 틀린 요소 자리: ▲ 반사판 · ◆ 바람 띠. 본 맵 2 격자(L × A × N, 연료 ×1.5 포함) × 아이템 설정 전부 WIN 0.
# 사용: python t128aps.py refl|wind <seed> <초>
import sys, time, json, numpy as np
import sim33, t128a_lay as Y
def items(lay):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',))),
         ('tu_off', lambda l: dict(l, turret=[dict(t, item='ability_off') for t in l['turret']]), {})]
    if lay.get('wind'):
        s.append(('wind_ab_off', lambda l: dict(l, wind=[dict(w, item='ability_off') for w in l['wind']]), {}))
    return s
def wins(lay, Ls=range(0, 240, 15), As=range(0, 151, 6), Nmax=None, Nst=2, maxf=1100, stop=True):
    Nmax = Nmax or int(round(lay['fuel']*90))
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), np.arange(1, Nmax+1, Nst), indexing='ij')]
    out = {}
    for nm, fn, kw in items(lay):
        l = fn(lay) if fn else lay; w = 0
        for L in Ls:
            o = sim33.run(l, np.r_[0, L+AA], np.r_[0, L+AA+NN], L=L, maxf=L+maxf, **kw); w += int((o['res'] == 1).sum())
            if stop and w: break
        out[nm] = w
        if stop and w: break
    return out
def search(kind, seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0; G = np.array(Y.G)
    while time.time() - t0 < secs:
        p = G + rng.uniform(-330, 330, 2)
        if not (120 < p[0] < 1030 and 110 < p[1] < 540): continue
        if min(np.hypot(*(p - np.array(q))) for q in (Y.G, Y.SHIP, Y.TURRET['p'])) < 150: continue
        if abs(np.hypot(*(p - np.array(Y.PS))) - Y.MOON2['R']) < 60 or np.hypot(*(p - np.array(Y.PS))) < 110: continue
        if np.hypot(*(p - np.array(Y.OH))) < 90: continue
        pp = (round(float(p[0]), 1), round(float(p[1]), 1))
        if kind == 'refl':
            el = dict(refl=[dict(p=pp, ang=round(float(rng.uniform(-1.5, 1.5)), 2), len=120.0)])
        else:
            ang = float(np.degrees(np.arctan2(*(G - p)[::-1])) + rng.uniform(-50, 50))
            el = dict(wind=[dict(p=pp, size=(float(rng.choice([200, 240])), 110.0), ang=round(ang, 2))])
        lay = Y.main2(-1)
        for key, v in el.items(): lay[key] = list(lay.get(key, [])) + v
        k += 1
        if not any(wins(lay).values()):
            print('OK d %.0f' % float(np.hypot(*(p - G))), json.dumps(el), flush=True)
    print('tried', k)
if __name__ == '__main__':
    search(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]))
