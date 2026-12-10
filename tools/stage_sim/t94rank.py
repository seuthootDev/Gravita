# T94 후보 혼돈 순위: t94g 출력 줄들(stdin)의 칸마다 Goal을 두고 링 끔 A×N(A 0~120 step 4, N 0~60) 지도로
#  WIN 수·줄마다 WIN 덩어리 수(구멍)·마그네타 무효 WIN 수를 잰다. 점수 = WIN 중 "줄에서 가장 긴 덩어리" 합 / (덩어리 수 합).
#  사용: cat _tmp/k*.txt | python t94rank.py
import sys, json, re, numpy as np
import sim20
sim20.SGR_STEP = 1e-6
from sim20 import run
As = np.arange(0, 121, 4); Ns = np.arange(0, 61)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
out = []
for line in sys.stdin:
    js = line[line.index('{'):]; lay = json.loads(js)
    cells = [tuple(int(v) for v in m) for m in re.findall(r'np.int64\((\d+)\), np.int64\((\d+)\)', line)]
    for (x, y) in cells:
        l = dict(lay, G=[x, y])
        W = (run(l, AA, AA + NN, L=0, maxf=900)['res'] == 1).reshape(len(As), len(Ns))
        off = dict(l, planets=[dict(l['planets'][0], item='ability_off')] + l['planets'][1:])
        Wo = int((run(off, AA, AA + NN, L=0, maxf=900)['res'] == 1).sum())
        runs = 0; longest = 0
        for r in W:
            d = np.diff(np.concatenate([[0], r.astype(int), [0]])); k = int((d == 1).sum()); runs += k
            if k:
                st = np.where(d == 1)[0]; en = np.where(d == -1)[0]; longest += int((en - st).max())
        out.append((longest/max(1, runs), int(W.sum()), runs, Wo, x, y, js.strip()))
out.sort(key=lambda t: -t[0]*min(t[1], 300))
for t in out[:15]: print(f'질 {t[0]:.1f} WIN {t[1]} 덩어리 {t[2]} 무효WIN {t[3]} Goal ({t[4]},{t[5]})', t[6][:200])
