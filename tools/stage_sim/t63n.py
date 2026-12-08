# T63(나) 탐색: 34 배치 그대로 + Goal 자리 + 고정 폭풍(r40) 자리를 궤적(Goal·폭풍 없이 한 번 돌린 것)으로 고른다.
# python t63n.py [B1]  → Goal 후보 상위 + 각 Goal에서 폭풍 후보 상위
import sys, json, numpy as np, sim14 as S
from sim9 import HB, HULL_R, REACH
from t63n_fan import BASE
import os
B1 = int(os.environ.get('B1', sys.argv[1] if __name__ == '__main__' and len(sys.argv) > 1 else 24))
A2S = list(range(80, 320, 2)); LENS = list(range(1, 32)) + [999]
A2 = np.array([a for a in A2S for _ in LENS]); Ln = np.array([n for _ in A2S for n in LENS]); N = len(A2)
MAXF = 1000


def traces(**kw):
    o = S.run(json.loads(json.dumps(BASE)), np.zeros(N, int), np.full(N, B1), A2=A2, B2=A2 + Ln, maxf=MAXF, trace=True, **kw)
    X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
    dead = np.where(o['res'] == 0, MAXF + 5, o['fr'] - 1)  # 마지막으로 살아 있던 trace 인덱스 + 1
    F = np.arange(len(X))[:, None]
    alive = F < dead[None, :] - 0
    return X, Y, alive, o


def first_hit(X, Y, alive, p, rad):
    h = (np.hypot(X - p[0], Y - p[1]) < rad) & alive
    any_ = h.any(0); return np.where(any_, h.argmax(0), 10**6)


def runs(v):
    out = []; s = None
    for i, x in enumerate(v):
        if x and s is None: s = i
        if not x and s is not None: out.append((s, i - 1)); s = None
    if s is not None: out.append((s, len(v) - 1))
    return out


def score(tg):
    W = tg < 10**6; a2u = np.array(A2S)
    good = np.array([W[(A2 == a) & (Ln != 999)].sum() >= 3 for a in a2u])
    rr = runs(good); best = max([(e - s + 1) * 2 for s, e in rr], default=0)
    hold = int((W & (Ln == 999)).sum())
    return W, best, hold


def bad_zone(p):
    x, y = p
    return (570 <= x <= 1128 and 470 <= y <= 640) or y >= 575 or x < 40 or x > 1112 or y < 40


if __name__ == '__main__':
    X, Y, al, o = traces()
    Xa, Ya, ala, _ = traces(ability_on=False)
    GR = 26 + REACH
    res = []
    for gx in range(300, 1113, 24):
        for gy in range(40, 600, 24):
            if bad_zone((gx, gy)): continue
            if np.hypot(gx - 697, gy - 317) < 150 or np.hypot(gx - 258, gy - 255) < 300: continue
            tg = first_hit(X, Y, al, (gx, gy), GR); W, best, hold = score(tg)
            if best < 80 or hold: continue
            ta = first_hit(Xa, Ya, ala, (gx, gy), GR)
            if (ta < 10**6).sum() > 3: continue
            res.append((best, int(W.sum()), gx, gy, int(np.median(tg[W]))))
    res.sort(reverse=True)
    print('goals', len(res)); [print(r) for r in res[:25]]
    json.dump(res, open('t63n_goals.json', 'w'))
