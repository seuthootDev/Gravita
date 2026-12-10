# T96n 흔들기 2: (E,P,fan,Sn,X2) 전체 배치 — 점수 = 모으는 점 비율 − 0.05 × (흘러가는 퍼즐 줄의 새 WIN + 새 끝없음).
#  사용: python t96n_r2.py "E:P:fan:Sn" X2x,X2y <seed> [sec]
import sys, time, numpy as np, t96n as K, t96n_s as T, t96n_r as Rr
RC, DG = 34.0, 65.0
PEN = [float(__import__("os").environ.get("T96N_PEN", 0.05))]
def build(E, P, fan, Sn, X2, c2, arr):
    l = T.lay(E, P, fan, Sn, (0, 0), int(__import__('os').environ.get('T96N_W', 2000)), 648, extra=[dict(p=tuple(c2), partner=5, off=(0, 0), r=RC), dict(p=tuple(X2), partner=4, off=(0, 0))])
    l['G'] = (round(X2[0] + DG*np.cos(np.radians(arr))), round(X2[1] + DG*np.sin(np.radians(arr)))); return l
def x2ok(X2, E, P, Sn, c2):
    if not (1250 <= X2[0] <= 1960 and 60 <= X2[1] <= 588): return False
    return min(np.hypot(X2[0]-E[0], X2[1]-E[1]), np.hypot(X2[0]-c2[0], X2[1]-c2[1])) > 120 and np.hypot(X2[0]-P[0], X2[1]-P[1]) > 160 and np.hypot(X2[0]-Sn[0], X2[1]-Sn[1]) > 200
def full_score(E, P, fan, Sn, X2, sub):
    s, c2 = Rr.score(E, P, fan, Sn, sub, RC)
    if c2 is None or not x2ok(X2, E, P, Sn, c2): return -1, None, None
    l = build(E, P, fan, Sn, X2, c2, Rr.ARR[0]); G = l['G']
    if not (40 <= G[0] <= 1960 and 40 <= G[1] <= 608): return -1, None, None
    D = K.drift_rows(); q = K.run(l, D, maxf=4000); bad = int(((q['res'] == 1) | (q['res'] == 0)).sum())
    return s - PEN[0]*bad, (c2, G, bad), l
if __name__ == '__main__':
    p = sys.argv[1].split(':'); E, P = [tuple(map(float, v.split(','))) for v in p[:2]]; fan = float(p[2]); Sn = tuple(map(float, p[3].split(',')))
    X2 = tuple(map(float, sys.argv[2].split(','))); seed = int(sys.argv[3]); sec = float(sys.argv[4]) if len(sys.argv) > 4 else 230
    R, r0, w, C = K.entries(); sub = C[np.random.default_rng(5).choice(len(C), 300, replace=False)]
    rng = np.random.default_rng(seed); cur = [E, P, fan, Sn, X2]; cs_, info, _ = full_score(*cur, sub); print('start %.3f' % cs_, info, flush=True); t0 = time.time(); it = 0; sc = 25.0
    while time.time() - t0 < sec:
        it += 1; cand = list(cur); m = rng.integers(0, 5)
        cand[m] = cand[m] + rng.normal(0, sc/2) if m == 2 else (cand[m][0] + rng.normal(0, sc*(3 if m == 4 else 1)), cand[m][1] + rng.normal(0, sc*(3 if m == 4 else 1)))
        s, inf, _ = full_score(*cand, sub)
        if s > cs_: cs_, info, cur = s, inf, cand; print('%4d %.3f' % (it, s), '"%.0f,%.0f:%.0f,%.0f:%.0f:%.0f,%.0f" X2 %.0f,%.0f' % (*cur[0], *cur[1], cur[2], *cur[3], *cur[4]), info, flush=True)
    print('iters', it, 'best %.3f' % cs_, '"%.0f,%.0f:%.0f,%.0f:%.0f:%.0f,%.0f" %.0f,%.0f' % (*cur[0], *cur[1], cur[2], *cur[3], *cur[4]), info)
