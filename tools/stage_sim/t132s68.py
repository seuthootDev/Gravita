# T132s Stage 68 기본 여유 폭(기본 A0 2f — 저장 L60 [120,168] = A 60 N 48, 근처 최대 3f) 넓히기.
#  python t132s68.py chk L A N            한 입력(출발 기준 상대 A) 결과 (sim33)
#  python t132s68.py scan L0 L1 [Lstep]   L×A×N 표에서 기본 WIN(별 안 먹음, 연료 70~95%) 칸마다 (A 폭, N 폭, L 폭) 최상
import sys, os, numpy as np
import sim33 as S
from t116ag import at_L
LAY = {"fuel": 1.0, "ship": [550, 129], "v0": [-101, 136], "planets": [{"cls": 1, "p": [691, 246]}, {"cls": 0, "p": [925, 245], "ab": "ice"}],
       "turret": [{"p": [698, 518], "kind": "freeze", "aim": -123.8, "reach": 451, "period": 240, "phase": 2.0667},
                  {"p": [336, 188], "kind": "laser", "aim": 13.2, "reach": 280, "period": 240, "phase": 1.1}],
       "G": [1020, 84], "star": [828, 318]}
AR = np.arange(0, 181); NR = np.arange(0, 61)
def run_L(L, A, B):
    return S.run(at_L(LAY, int(L)), np.asarray(A), np.asarray(B), L=0, maxf=1500, shift=int(L))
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
        L, a, n = map(int, sys.argv[2:5])
        o = run_L(L, [a], [a + n])
        print(int(o['res'][0]), int(o['fr'][0]) + L, bool(o['got'][0]), round(float(o['used'][0]), 3))
    if cmd == 'scan':
        L0, L1 = int(sys.argv[2]), int(sys.argv[3]); st = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        Ls = list(range(L0 - 8, L1 + 9))
        A, N = (x.ravel() for x in np.meshgrid(AR, NR, indexing='ij'))
        W = {}; G = {}
        for L in Ls:
            o = run_L(L % 240 if False else L, A, A + N)
            W[L] = (o['res'] == 1).reshape(len(AR), len(NR)); G[L] = o['got'].reshape(len(AR), len(NR))
        out = []
        for L in range(L0, L1 + 1, st):
            M = W[L] & ~G[L]
            for i, k in zip(*np.where(M)):
                if not (42 <= NR[k] <= 57): continue
                at = lambda l, a, b: l in W and 0 <= a < len(AR) and 0 <= b < len(NR) and W[l][a, b] and not G[l][a, b]
                aw = run_(lambda s: at(L, i + s, k)); nw = run_(lambda s: at(L, i, k + s) or (k + s > 60 and at(L, i, 60)))
                lw = run_(lambda s: at(L + s, i, k))
                out.append((min(aw, nw, lw), (aw, nw, lw), L, int(AR[i]), int(NR[k])))
        out.sort(key=lambda r: (-r[0], -sum(r[1])))
        print('cells', len(out))
        for r in out[:25]: print(r)
