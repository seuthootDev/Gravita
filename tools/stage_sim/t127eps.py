# T127e 틀린 요소 자리(sim32): ● 오렌지 행성 L · ◆ 오렌지 반사판. 본 맵 2 격자(L × N1 × D2 × N2) × 아이템 설정 → WIN 0이어야.
#  사용: python t127eps.py pl|rf <seed> <개수>   — 후보마다 격자 WIN 수와 "길에 닿는 정도"(가까이 지난 계획 비율).
import sys, json, numpy as np
import sim32, t127e_lay as Y, t127ex as X


def items(lay, el_planet=None):
    """(이름, 배치, run kw) — 저장 아이템 설정."""
    out = [('none', lay, {}), ('boost', lay, dict(ship_items=('fuel_boost',))), ('shield', lay, dict(ship_items=('shield',)))]
    for it in ('gravity_up', 'gravity_down', 'gravity_off'):
        ps = [dict(q) for q in lay['planets']]; ps[0]['item'] = it; out.append(('pm_' + it, dict(lay, planets=ps), {}))
    tu = [dict(t, item='ability_off') for t in lay['turret']]; out.append(('laser_off', dict(lay, turret=tu), {}))
    if el_planet is not None:
        for it in ('gravity_up', 'gravity_down', 'gravity_off'):
            ps = [dict(q) for q in lay['planets']]; ps[el_planet]['item'] = it; out.append(('el_' + it, dict(lay, planets=ps), {}))
    return out


def wins(lay, Ls, P, el_planet=None, stop=True):
    tot = {}
    for name, l2, kw in items(lay, el_planet):
        s = 0
        for L in Ls:
            o, _ = X.run2L(l2, P, int(L), **kw); s += int((o['res'] == 1).sum())
            if s and stop: break
        tot[name] = s
        if s and stop: break
    return tot


def lay_with(kind, prm):
    lay = Y.main2(-1)
    if kind == 'pl': lay['planets'] = list(lay['planets']) + [dict(p=prm['p'], cls=2)]
    else: lay['refl'] = [dict(p=prm['p'], ang=prm['ang'], len=120.0)]
    return lay


if __name__ == '__main__':
    kind, seed, cnt = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    rng = np.random.default_rng(seed); P = X.grid(42, 3, 15, 2); Ls = range(0, 120, 20)
    k = 0
    while k < cnt:
        p = (float(rng.uniform(560, 1100)), float(rng.uniform(80, 700)))
        if np.hypot(p[0]-Y.PM[0], p[1]-Y.PM[1]) < 190 or np.hypot(p[0]-Y.E[0], p[1]-Y.E[1]) < 110 or np.hypot(p[0]-Y.OH[0], p[1]-Y.OH[1]) < 90: continue
        prm = dict(p=p, ang=float(rng.uniform(-np.pi/2, np.pi/2)))
        lay = lay_with(kind, prm); k += 1
        w = wins(lay, Ls, P, el_planet=1 if kind == 'pl' else None)
        o, _ = X.run2L(lay, P, 0, trace=True)
        tr = o['tr']; xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr])
        near = (np.hypot(xs - p[0], ys - p[1]).min(0) < (120 if kind == 'pl' else 70)).mean()
        print('OK' if sum(w.values()) == 0 else 'NO', 'near %.2f' % near, json.dumps(prm), w if sum(w.values()) else '', flush=True)
