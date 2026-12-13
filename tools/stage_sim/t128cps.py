# T128c 틀린 요소 자리: ▲ 반사판 · ◆ 행성 S. 폭풍은 빼기만 하므로 포대 없이(정적, L 0) 격자 × 아이템 설정 전부 WIN 0이면 L 전부 0.
# 사용: python t128cps.py refl|ps <seed> <초>   /  확인: python t128cps.py check
import sys, time, json, numpy as np
import sim33, t128c_lay as Y


def items(lay):
    s = [('none', None, {}), ('fuel_boost', None, dict(ship_items=('fuel_boost',))), ('shield', None, dict(ship_items=('shield',)))]
    if lay.get('planets'):
        for it in ('gravity_up', 'gravity_down', 'gravity_off', 'ability_off'):
            s.append((it, lambda l, it=it: dict(l, planets=[dict(p, item=it) for p in l['planets']]), {}))
    if lay.get('refl'):
        s.append(('refl_ab_off', lambda l: dict(l, refl=[dict(r, item='ability_off') for r in l['refl']]), {}))
    return s


def wins(lay, As=range(0, 151, 3), Nst=1, maxf=1300, stop=True):
    Nmax = int(round(lay['fuel']*90))
    AA, NN = [g.ravel() for g in np.meshgrid(np.array(list(As)), np.arange(1, Nmax+1, Nst), indexing='ij')]
    out = {}
    for nm, fn, kw in items(lay):
        l = fn(lay) if fn else lay
        o = sim33.run(l, np.r_[0, AA], np.r_[0, AA+NN], L=0, maxf=maxf, **kw); w = int((o['res'] == 1).sum())
        out[nm] = w
        if stop and w: break
    return out


def ok_pos(p):
    if not (110 < p[0] < 1040 and 100 < p[1] < 548): return False
    if min(np.hypot(*(p - np.array(q))) for q in (Y.G, Y.SHIP, Y.DEP['p'], Y.OH)) < 140: return False
    return np.hypot(*(p - np.array(Y.MAG['p']))) > 160


def search(kind, seed, secs):
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0; c = np.array([520.0, 400.0])
    while time.time() - t0 < secs:
        p = c + rng.uniform(-420, 420, 2)
        if not ok_pos(p): continue
        pp = (round(float(p[0]), 1), round(float(p[1]), 1))
        if kind == 'refl':
            el = dict(refl=[dict(p=pp, ang=round(float(rng.uniform(-1.5, 1.5)), 2), len=120.0)])
        else:
            el = dict(planets=[dict(p=pp, cls=0)])
        lay = Y.main2(-1, turret=[])
        for key, v in el.items(): lay[key] = list(lay.get(key, [])) + v
        k += 1
        if not any(wins(lay).values()):
            # 출발 길에 가까울수록 "꺾어 줄 것처럼" 보임 → 방치 궤적까지 거리
            o = sim33.run(Y.main2(-1, turret=[]), [0], [0], L=0, maxf=600, trace=True)
            xs = np.array([t[0][0] for t in o['tr']]); ys = np.array([t[1][0] for t in o['tr']])
            print('OK dpath %.0f' % float(np.hypot(xs-p[0], ys-p[1]).min()), json.dumps(el), flush=True)
    print('tried', k)


if __name__ == '__main__':
    if sys.argv[1] == 'check':
        for k in (1, 2):
            print('WRONG', k, wins(Y.main2(k, turret=[]), stop=False), flush=True)
    else:
        search(sys.argv[1], int(sys.argv[2]), float(sys.argv[3]))
