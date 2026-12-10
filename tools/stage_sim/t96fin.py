# T96 Stage 55 피날레(진짜 물리) 탐색·확인. env T96 = 퍼즐 배치(f4), FIN = 피날레 json(p, r, G, rail, boosters, wind).
#  진입 상태 = 저장 해법 셋 + 창 안 WIN 표본. 사용: python t96fin.py [states|check|search <seed> <수>]
import os, sys, json, numpy as np
import sim21
from sim21 import run
from sim9 import PLANET
import t96y
LAY = t96y.LAY


def samples(lay):
    S = [(200, 36, 0, 19, None), (200, 24, 20, 30, None), (200, 45, 0, 0, 'gravity_off')]
    rng = np.random.default_rng(1)
    for L in (0, 60, 180, 240, 280):
        for n1 in (18, 27, 36, 45):
            for d2 in (0, 20):
                S.append((L, n1, d2, 45, None))
    return S


def runs(lay, S, **kw):
    out = []
    for (L, n1, d2, n2, it) in S:
        l0 = t96y.with_item(lay, 0, it) if it else lay
        a2 = int(t96y.chf(l0, np.array([n1]))[0]) + 1 + d2
        o = run(l0, [0], [n1], L=0, A2=np.array([a2]), B2=np.array([a2 + n2]), maxf=1600, shift=[L], trace=True, **kw)
        out.append(o)
    return out


def finlay(F):
    lay = dict(LAY); lay.pop('G', None); lay.pop('GR', None)
    lay['rail'] = list(LAY['rail']) + [dict(pts=F['rail'])]
    lay['fin'] = dict(p=F['p'], r=F['r'], G=F['G'], vmax=900, maxf=600, boosters=F['boosters'])
    if F.get('wind'): lay['wind'] = F['wind']
    lay['wb'] = F.get('wb', [0, 0, 2400, 900])
    return lay


if __name__ == '__main__':
    arg = sys.argv[1]
    if arg == 'states':
        S = samples(LAY); O = runs(dict(LAY, GR=72.0), S)
        for s, o in zip(S, O):
            if o['res'][0] != 1: print(s, 'res', o['res'][0]); continue
            f = int(o['fr'][0]) - 1; t = o['tr'][f]
            print(s, 'fr', f, 'pos', round(float(t[0][0])), round(float(t[1][0])), 'v', round(float(t[2][0])), round(float(t[3][0])), 'sp', round(float(np.hypot(t[2][0], t[3][0]))))
    if arg == 'check':
        F = json.loads(os.environ['FIN']); lay = finlay(F); S = samples(lay); O = runs(lay, S)
        for s, o in zip(S, O):
            print(s, 'res', int(o['res'][0]), 'fin_f', int(o['fin_f'][0]), 'age', int(o['fin_age'][0]), 'board', int(o['board_f'][0]))


def search(seed, cnt):
    rng = np.random.default_rng(seed)
    S0 = samples(LAY); S = S0[:3] + [S0[i] for i in (3, 4, 6, 8, 9, 10)]
    best = []; cnt_bad = [0, 0]
    for _ in range(cnt):
        rail = [[1488, 398], [1580, 402], [1680, 392], [1770, 372]]
        x = 1770.0; B = []; s0 = rng.choice([-1, 1]); sp0 = int(rng.choice([-1, 1]))
        for i in range(4):
            x += rng.uniform(150, 250); side = s0*(1 if i % 2 == 0 else -1)
            B.append(dict(cls=0, p=[round(x), round(372 + side*rng.uniform(70, 120) + rng.uniform(-30, 30))], ab='magnetar', spin=sp0*(1 if i % 2 == 0 else -1)))
        wi = int(rng.integers(0, 3)); wx = (B[wi]['p'][0] + B[wi + 1]['p'][0])/2
        wind = [dict(p=[round(wx), 372 + round(rng.uniform(-60, 60))], size=[200, 140], ang=float(rng.uniform(-25, 25)), acc=120)]
        F = dict(p=[1500, 372], r=72, G=[-9999, 0], rail=rail, boosters=B, wind=wind, wb=[0, 0, round(x + 300), 900])
        lay = finlay(F); O = runs(lay, S)
        if any(o['fin_f'][0] < 0 for o in O): continue
        tr = [np.array([(t[0][0], t[1][0]) for t in o['tr'][int(o['fin_f'][0]):]]) for o in O]
        bad = False
        for T in tr:
            for b in B:
                if np.hypot(*(T - b['p']).T).min() < 52: bad = True
        if bad: cnt_bad[0] += 1; continue
        ref = tr[0]; ok = None
        for j in range(len(ref) - 1, 0, -3):
            q = ref[j]
            if q[0] < B[-1]['p'][0] + 40 or not (60 < q[1] < 840) or q[0] > x + 260: continue
            if all(np.hypot(*(T - q).T).min() < 36 for T in tr): ok = q; break
        if ok is None: cnt_bad[1] += 1; continue
        F['G'] = [round(float(ok[0])), round(float(ok[1]))]
        spread = max(np.hypot(*(T - ok).T).min() for T in tr)
        print(json.dumps(F), round(float(spread), 1), flush=True)
    print('#bad', cnt_bad, file=sys.stderr)


if __name__ == '__main__' and sys.argv[1] == 'search':
    search(int(sys.argv[2]), int(sys.argv[3]))
