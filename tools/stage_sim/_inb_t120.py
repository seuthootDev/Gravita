# INBOX 2026-12-22 11:00: Stage 120 기본 해법 출발 L 0..360 훑기 (sim37, 전체 배치 + 피날레, R==1 = Goal)
import sys, os, time, json, numpy as np, sim37, t142j_lay as LY
l = LY.base(); MF = 2700
def run(L, a1, n1, gg, n2):
    a1, n1, gg, n2 = [np.asarray(x, int).ravel() for x in np.broadcast_arrays(a1, n1, gg, n2)]
    A = L + a1; B = A + n1; A2 = B + gg; B2 = A2 + n2
    return sim37.run(l, A, B, A2=A2, B2=B2, L=int(L), maxf=int(L) + MF)
if __name__ == '__main__':
    t = time.time(); q = run(432, [80], [33], [74], [21]); print('SOL', q['res'], q['used'], time.time() - t)
    r = np.random.default_rng(0); n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    t = time.time(); q = run(100, r.integers(0, 300, n), r.integers(0, 60, n), r.integers(0, 400, n), r.integers(0, 60, n)); print(n, 'sims', round(time.time() - t, 1), 's', np.unique(q['res'], return_counts=True))
