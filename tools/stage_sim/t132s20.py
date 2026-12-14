# T132s Stage 20 조작 여유 폭 넓히기(시뮬 sim26 = 퍼즐 old_lay, 옛 Goal (84,300) = 피날레 입구).
#  python t132s20.py map [json 변경]       A(출발 뒤) × n 지도 + 띠 요약
#  python t132s20.py search <초>           배치 무작위 훑기 → 기본·별 모두 ≥ 6f 자리 찾기
import sys, json, time, numpy as np, sim26 as S, t96k as K
LF = 30
AR = np.arange(0, 30); NR = np.arange(25, 56)

import os, t96s2 as B2
FULL = os.environ.get('FULL') == '1'  # 1 = 피날레까지(웜홀 입구 = 옛 Goal 자리, WIN = 마지막 Goal) — 엔진 측정과 같은 판정

def lay_of(ch):
    if FULL:
        lay = B2.fin_lay(os.path.join(os.path.dirname(os.path.abspath(__file__)), 't96s3_best.json'))
        lay['worm'] = [dict(w) for w in lay['worm']]
    else:
        lay = K.old_lay()
    lay['planets'] = [dict(x) for x in lay['planets']]
    for k, v in ch.items():
        if k == 'G' and FULL: lay['worm'][0]['p'] = tuple(v)
        elif k == 'ice': lay['planets'][1]['p'] = tuple(v)
        elif k == 'fire': lay['planets'][0]['p'] = tuple(v)
        else: lay[k] = tuple(v) if isinstance(v, list) else v
    return lay

def grid(lay):
    AA, NN = np.meshgrid(AR, NR, indexing='ij'); A = AA.ravel() + LF; B = A + NN.ravel()
    r = S.run(lay, A, B, L=LF, maxf=LF + 1500)
    W = (r['res'] == 1).reshape(AA.shape); St = W & r['got'].astype(bool).reshape(AA.shape)
    return W, St

def runlen(v, i):
    if not v[i]: return 0
    lo = i
    while lo > 0 and v[lo - 1]: lo -= 1
    hi = i
    while hi < len(v) - 1 and v[hi + 1]: hi += 1
    return hi - lo + 1

def cells(M, need=6):
    """M 안 칸마다 (A 띠, n 띠) — 둘 다 ≥ need인 칸 목록(점수 = 작은 쪽)."""
    out = []
    for i, j in zip(*np.where(M)):
        a = runlen(M[:, j], i); n = runlen(M[i, :], j)
        out.append((min(a, n), a, n, int(AR[i]), int(NR[j])))
    return sorted(out, reverse=True)

def evaluate(ch):
    lay = lay_of(ch); W, St = grid(lay)
    bc = cells(W & ~St)  # 기본: 별 안 먹는 칸, 띠는 WIN 전체로 잼(측정과 같음)
    bc = [(min(runlen(W[:, j := int(np.where(NR == n)[0][0])], int(np.where(AR == a)[0][0])), runlen(W[int(np.where(AR == a)[0][0]), :], j)), a, n) for _, _, _, a, n in bc]
    bc.sort(reverse=True)
    sc = cells(St)
    return W, St, (bc[0] if bc else (0, 0, 0)), (sc[0] if sc else (0, 0, 0, 0, 0))

if __name__ == '__main__' and sys.argv[1] == 'map':
    ch = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    W, St, b, s = evaluate(ch)
    print('cols n', NR[0], '..', NR[-1])
    for i, a in enumerate(AR):
        print(f'{a + LF:4d}', ''.join('S' if St[i, j] else ('w' if W[i, j] else '.') for j in range(len(NR))))
    print('base best (min, A, n)', b, 'star best (min, Arun, nrun, A, n)', s, 'wins', int(W.sum()), 'stars', int(St.sum()))

if __name__ == '__main__' and sys.argv[1] == 'search':
    rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 0); t0 = time.time(); best = []
    while time.time() - t0 < float(sys.argv[2]):
        ch = {'ice': [189 + rng.integers(-30, 31), 334 + rng.integers(-30, 31)], 'G': [84 + rng.integers(-20, 21), 300 + rng.integers(-25, 26)],
              'star': [344 + rng.integers(-60, 61), 328 + rng.integers(-40, 41)]}
        if rng.random() < 0.5: ch['fuel'] = round(0.9 + rng.integers(-2, 4) * 0.05, 2)
        W, St, b, s = evaluate(ch)
        sc = int(min(b[0], s[0]) * 100 + b[0] + s[0])
        best.append((sc, b, s, ch)); best.sort(key=lambda x: -x[0]); best = best[:8]
    for x in best: print(x[0], x[1], x[2], json.dumps(x[3], default=int))

def star_maps(ch, xs, ys):
    """별 자리 후보마다 St 지도(궤적 한 번 + 거리). 별 없이 돌린 W 기준."""
    lay = lay_of(ch); lay['star'] = None
    AA, NN = np.meshgrid(AR, NR, indexing='ij'); A = AA.ravel() + LF; B = A + NN.ravel()
    r = S.run(lay, A, B, L=LF, maxf=LF + 1500, trace=True)
    W = (r['res'] == 1); X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']])
    T = np.arange(X.shape[0])[:, None]; alive = T < (r['fr'] - LF)[None, :]
    out = {}
    for sx in xs:
        for sy in ys:
            hit = ((np.hypot(X - sx, Y - sy) < S.STAR_R) & alive).any(0)
            out[(sx, sy)] = (W & hit).reshape(AA.shape)
    return W.reshape(AA.shape), out

if __name__ == '__main__' and sys.argv[1] == 'star':
    ch = json.loads(sys.argv[2]); W, M = star_maps(ch, range(200, 470, 6), range(200, 440, 6)); res = []
    wb = cells(W)
    for k, St in M.items():
        if not St.any(): continue
        s = cells(St); b = [c for c in cells(W & ~St)]
        bb = max((min(runlen(W[:, int(np.where(NR == c[4])[0][0])], int(np.where(AR == c[3])[0][0])), runlen(W[int(np.where(AR == c[3])[0][0]), :], int(np.where(NR == c[4])[0][0]))), c[3], c[4]) for c in b) if b else (0, 0, 0)
        frac = St.sum() / W.sum()
        res.append((min(s[0][0], bb[0]) if s else 0, round(float(frac), 2), k, s[0] if s else None, bb))
    res = [x for x in res if x[1] <= float(sys.argv[3] if len(sys.argv) > 3 else 1)]; res.sort(key=lambda x: (-x[0], abs(x[1] - 0.3)))
    print('W', int(W.sum()), 'W best', wb[0])
    for x in res[:15]: print(x)

if __name__ == '__main__' and sys.argv[1] == 'search2':
    rng = np.random.default_rng(int(sys.argv[3])); t0 = time.time(); best = []; n = 0
    while time.time() - t0 < float(sys.argv[2]):
        ch = {'ice': [int(189 + rng.integers(-20, 21)), int(334 + rng.integers(-20, 21))], 'G': [int(84 + rng.integers(-5, 26)), int(300 + rng.integers(-5, 31))]}
        if rng.random() < 0.4: ch['fuel'] = round(0.9 + int(rng.integers(-2, 4)) * 0.05, 2)
        W, _, _, _ = evaluate(dict(ch, star=[0, 0])); n += 1
        wb = cells(W)
        if not wb or wb[0][0] < 8: continue
        W, M = star_maps(ch, range(200, 470, 10), range(180, 440, 10))
        for k, St in M.items():
            fr = St.sum() / W.sum()
            if not St.any() or fr > 0.45: continue
            s = cells(St)
            bb = max((min(runlen(W[:, int(np.where(NR == c[4])[0][0])], int(np.where(AR == c[3])[0][0])), runlen(W[int(np.where(AR == c[3])[0][0]), :], int(np.where(NR == c[4])[0][0]))) for c in cells(W & ~St)), default=0)
            best.append((int(min(s[0][0], bb)), int(s[0][0]), int(bb), round(float(fr), 2), k, ch))
        best.sort(key=lambda x: (-x[0], -x[1] - x[2])); best = best[:10]
    print('layouts', n)
    for x in best: print(x[:5], json.dumps(x[5]))
