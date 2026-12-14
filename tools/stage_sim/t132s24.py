# T132s Stage 24 조작 여유 폭 넓히기(시뮬 sim23 = 엔진, 한 번 밀기).
#  python t132s22.py map [json 변경]     A(출발 뒤) × n 지도(S 별, w WIN)
#  python t132s22.py star [json 변경]    별 자리 훑기 → 별 띠·기본 띠 모두 ≥ 6f 자리
import sys, json, numpy as np, sim23 as S
from t132s20 import runlen
LF = 30
AR = np.arange(0, 200); NR = np.arange(20, 56)
LAY = dict(ship=(149, 361), v0=(161, -1), fuel=0.7, vmax=410.0, G=(1008, 144), star=(1000, 204),
           planets=[dict(p=(880, 238), cls=1, ab='mag', spin=-1)], refl=[dict(p=(652, 358), ang=2.76, len=160.0)])

def cells(M):
    out = []
    for i, j in zip(*np.where(M)):
        a = runlen(M[:, j], i); n = runlen(M[i, :], j)
        out.append((min(a, n), a, n, int(AR[i]) + LF, int(NR[j])))
    return sorted(out, reverse=True)

def lay_of(ch):
    lay = dict(LAY); lay['planets'] = [dict(x) for x in LAY['planets']]
    for k, v in ch.items(): lay[k] = tuple(v) if isinstance(v, list) else v
    return lay

def maps(ch, stars):
    lay = lay_of(ch); lay['star'] = None
    AA, NN = np.meshgrid(AR, NR, indexing='ij'); A = AA.ravel() + LF; B = A + NN.ravel()
    r = S.run(lay, A, B, L=LF, maxf=LF + 1500, trace=True)
    W = (r['res'] == 1); X = np.array([t[0] for t in r['tr']]); Y = np.array([t[1] for t in r['tr']])
    T = np.arange(X.shape[0])[:, None]; alive = T < (r['fr'] - LF)[None, :]
    alive &= W[None, :]
    ti, ri = np.nonzero(alive); px = X[ti, ri]; py = Y[ti, ri]
    out = {}
    for sx, sy in stars:
        m = (np.abs(px - sx) < S.STAR_R) & (np.abs(py - sy) < S.STAR_R)
        m[m] = np.hypot(px[m] - sx, py[m] - sy) < S.STAR_R
        hit = np.zeros(W.shape, bool); hit[ri[m]] = True
        out[(sx, sy)] = hit.reshape(AA.shape)
    return W.reshape(AA.shape), out

def base_best(W, St):
    b = [(min(runlen(W[:, j], i), runlen(W[i, :], j)), int(AR[i]) + LF, int(NR[j])) for i, j in zip(*np.where(W & ~St))]
    return max(b) if b else (0, 0, 0)

if __name__ == '__main__':
    ch = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    if sys.argv[1] == 'map':
        st = tuple(ch.pop('star', LAY['star']))
        W, M = maps(ch, [st]); St = M[st]
        print('cols n', NR[0], '..', NR[-1])
        for i, a in enumerate(AR):
            if W[i].any(): print(f'{a + LF:4d}', ''.join('S' if St[i, j] else ('w' if W[i, j] else '.') for j in range(len(NR))))
        print('base', base_best(W, St), 'star', cells(St)[:3], 'wins', int(W.sum()), 'stars', int(St.sum()))
    if sys.argv[1] == 'star':
        xs = range(int(ch.pop("x0", 700)), int(ch.pop("x1", 1110)), 6); ys = range(int(ch.pop("y0", 60)), int(ch.pop("y1", 420)), 6)
        W, M = maps(ch, [(x, y) for x in xs for y in ys]); res = []
        for k, St in M.items():
            if not St.any(): continue
            s = cells(St)[0]; b = base_best(W, St); fr = St.sum() / W.sum()
            if fr <= 0.35: res.append((int(min(s[0], b[0])), round(float(fr), 2), k, [int(v) for v in s], b[0]))
        res.sort(key=lambda x: (-x[0], abs(x[1] - 0.25)))
        print('W', int(W.sum()))
        for x in res[:25]: print(x)
