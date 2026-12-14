# T132s Stage 67 별 여유 폭(별 N0 2f — 옛 별 해법 L150 [158,188,464,472]는 N0 29~30만 WIN: 31f째 남은 연료 1프레임이 궤도를 바꿈).
#  python t132s67.py chk L A1 N1 A2 N2 [sx,sy]   한 입력(출발 기준 상대 프레임) 결과 (sim33)
#  python t132s67.py sscan Ls x0,x1,y0,y1,step   N1·N2 = 끝까지 꾹, (L, A1, A2) 표에서 별 자리마다 최상 칸(A1 폭 × A2 폭 × L 폭)
import sys, os, numpy as np
import sim33 as S
from t116bg import at_L
LAY = {"fuel": 0.5, "ship": [726, 511], "v0": [-157, 69], "planets": [{"cls": 1, "p": [682, 392], "ab": "fire"}],
       "turret": [{"p": [481, 234], "kind": "tanker", "aim": 28.5, "reach": 376, "period": 300, "phase": 3.55},
                  {"p": [734, 127], "kind": "laser", "aim": 80.9, "reach": 324, "period": 300, "phase": 1.4833}],
       "G": [948, 324], "star": [656, 252]}
HOLD = 60
def lay(st, L): return at_L(dict(LAY, star=list(st) if st else None), L)
def P(s): return tuple(int(v) for v in s.split(','))
def run_(f, cap=8):
    n = 1
    for sg in (1, -1):
        for s in range(1, cap + 1):
            if f(sg * s): n += 1
            else: break
    return n
if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'chk':
        L, a, n, a2, n2 = map(int, sys.argv[2:7]); st = P(sys.argv[7]) if len(sys.argv) > 7 else tuple(LAY['star'])
        o = S.run(lay(st, L), [a], [a + n], A2=[a2], B2=[a2 + n2], L=0, maxf=1500)
        print(int(o['res'][0]), int(o['fr'][0]) + L, bool(o['got'][0]), round(float(o['used'][0]), 3), int(o['cap_n'][0]))
    if cmd == 'sscan':
        Ls = [int(v) for v in sys.argv[2].split(',')]; x0, x1, y0, y1, sp = P(sys.argv[3])
        AR = np.arange(0, 121, 1); A2R = np.arange(0, 600, 2)
        allres = []
        for L in Ls:
            A, A2 = (x.ravel() for x in np.meshgrid(AR, A2R, indexing='ij'))
            o0 = S.run(lay(None, L), A, A + HOLD, A2=A2, B2=A2 + HOLD, L=0, maxf=1500)
            idx = np.where(o0['res'] == 1)[0]
            print('L', L, 'wins', len(idx), file=sys.stderr)
            if not len(idx): continue
            o = S.run(lay(None, L), A[idx], A[idx] + HOLD, A2=A2[idx], B2=A2[idx] + HOLD, L=0, maxf=1500, trace=True)
            fr = o['fr']; idx2 = np.arange(len(idx))
            X = np.array([t[0] for t in o['tr']]); Y = np.array([t[1] for t in o['tr']])
            alive = np.arange(len(o['tr']))[:, None] < fr[None, :]
            allres.append((L, idx, X, Y, alive, len(AR), len(A2R)))
        # base path (L110 [18,48] cap+..): exclude stars it touches
        ob = S.run(lay(None, 110), [18], [48], A2=[61], B2=[66], L=0, maxf=1500, trace=True)
        bx = np.array([t[0][0] for t in ob['tr']]); by = np.array([t[1][0] for t in ob['tr']]); bfr = int(ob['fr'][0])
        R = 16 + S.REACH; out = []
        for x in range(x0, x1 + 1, sp):
            for y in range(y0, y1 + 1, sp):
                if (np.hypot(bx[:bfr] - x, by[:bfr] - y) < R + 6).any(): continue
                for (L, idx, X, Y, alive, na, n2) in allres:
                    hit = (alive & (np.hypot(X - x, Y - y) < R)).any(0)
                    M = np.zeros(na * n2, bool); M[idx[hit]] = True; M = M.reshape(na, n2)
                    if not M.any(): continue
                    best = None
                    for i, k in zip(*np.where(M)):
                        at = lambda a, b: 0 <= a < na and 0 <= b < n2 and M[a, b]
                        aw = run_(lambda s: at(i + s, k)); bw = run_(lambda s: at(i, k + s), 4) * 2
                        r = (min(aw, bw), aw, bw, int(AR[i]), int(A2R[k]))
                        if best is None or r[:3] > best[:3]: best = r
                    out.append((best[0], best[1], best[2], L, best[3], best[4], int(M.sum()), (x, y)))
        out.sort(key=lambda r: (-r[0], -r[1]))
        [print(r) for r in out[:40]]
