# T70 출발 L 검사: 저장 해법(내림 기준 A·N)을 L마다 옮겨 WIN인 L 창 + L < 30 아무 추진 WIN 0 + 출발과 함께 밀기.
import sys, numpy as np
from sim16 import run
from t70c import LAY, EX, L0
A0, N0, SA, SN = (int(v) for v in sys.argv[1:5])  # 기본 A N, 별 A N (내림 기준)
D = EX - L0
for nm, a, n in (('기본', A0, N0), ('별', SA, SN)):
    Ls = np.arange(0, 360); ok = []
    for L in Ls:
        o = run(LAY, [L + D + a], [L + D + a + n], L=L, maxf=L + 1500)
        ok.append((int(o['res'][0]), bool(o['got'][0])))
    w = [L for L, (r, g) in zip(Ls, ok) if r == 1 and (g or nm == '기본')]
    runs = []; s = None
    for L in Ls:
        good = L in w
        if good and s is None: s = L
        if not good and s is not None: runs.append((s, L-1)); s = None
    if s is not None: runs.append((s, 359))
    print(nm, 'WIN L', len(w), runs)
tot = 0
for L in range(0, 30, 3):
    As = np.arange(L, L + 900, 6); Ns = np.arange(1, 61, 2)
    A = np.repeat(As, len(Ns)); N = np.tile(Ns, len(As))
    o = run(LAY, A, A + N, L=L, maxf=L + 1500); tot += int((o['res'] == 1).sum())
print('L<30 아무 추진 WIN', tot)
Ls = np.arange(0, 360, 2); Ns = np.arange(0, 61)
w = 0
for L in Ls:
    o = run(LAY, np.full(len(Ns), L), L + Ns, L=L, maxf=L + 1500); w += int((o['res'] == 1).sum())
print('출발과 함께 밀기 WIN', w)
