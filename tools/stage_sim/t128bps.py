# T128b 틀린 요소 자리: ▲ 자기장 행성 S(mag) · ◆ 반사판. 본 맵 2 격자(L × A × N, 연료 ×1.5 포함) × 아이템 설정 전부 WIN 0.
# 사용: python t128bps.py mag|refl <seed> <초>
import sys, time, json, numpy as np
import sim33, t128b_lay as Y
def items(lay):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    if lay.get('planets'):
        for it in ('gravity_up', 'gravity_down', 'gravity_off', 'ability_off'):
            s.append((it, lambda l, it=it: dict(l, planets=[dict(p, item=it) for p in l['planets']]), {}))
    if lay.get('refl'):
        s.append(('refl_ab_off', lambda l: dict(l, refl=[dict(r, item='ability_off') for r in l['refl']]), {}))
    return s
def wins(lay, Ls=range(0, 300, 25), As=range(0, 151, 6), Nmax=None, Nst=2, maxf=1100, stop=True):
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
def ok_pos(p):
    if not (120 < p[0] < 1030 and 110 < p[1] < 540): return False
    if min(np.hypot(*(p - np.array(q))) for q in (Y.G, Y.SHIP, Y.GUN['p'], Y.OH)) < 140: return False
    if abs(p[1] - Y.SHIP[1]) < 60 and p[0] < Y.OH[0] + 60: return False   # 본 맵 1 출발 길(블랙홀까지) 위는 피함
    return np.hypot(*(p - np.array(Y.PM))) > 150
def search(kind, seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0; G = np.array(Y.G)
    while time.time() - t0 < secs:
        p = G + rng.uniform(-400, 400, 2)
        if not ok_pos(p): continue
        pp = (round(float(p[0]), 1), round(float(p[1]), 1))
        if kind == 'refl':
            el = dict(refl=[dict(p=pp, ang=round(float(rng.uniform(-1.5, 1.5)), 2), len=120.0)])
        else:
            el = dict(planets=[dict(p=pp, cls=0, ab='mag', spin=int(rng.choice([-1, 1])))])
        lay = Y.main2(-1); lay['turret'] = [Y.gun(True)]
        for key, v in el.items(): lay[key] = list(lay.get(key, [])) + v
        k += 1
        if not any(wins(lay).values()):
            print('OK d %.0f' % float(np.hypot(*(p - G))), json.dumps(el), flush=True)
    print('tried', k)
if __name__ == '__main__':
    search(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]))
