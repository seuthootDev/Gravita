# T15b Stage 7 배치 탐색(등급 고정 값). 출력: 점수 튜플(전부 누르기 WIN L 수, 연료OK L 수, 연료OK WIN 수, Goal, L범위, 최대 간격)
import sys, itertools, numpy as np
from goalmap7 import main
PL = {0: (2.7e6, 200, 60, 40), 1: (6.75e6, 240, 60, 50)}
for pc, py, R, w, sy in itertools.product((0, 1), (240, 200), (210, 240), (-0.6, 0.6, -0.45, 0.45), (450, 560)):
    s, r, md, b = PL[pc]
    lay = {"ship": [90, sy], "v0": [50, 0], "fuel": 2.0,
           "planet": {"p": [600, py], "s": s, "r": r, "md": md, "b": b},
           "moon": {"c": [600, py], "R": R, "w": w, "phase": 0.0, "s": 1.1e6, "r": 130, "md": 40},
           "gapmin": 120, "Lstep": 8, "linemin": 60, "lenr": [0, 121, 8], "cheap": 0.5}
    out = main(lay, 3)
    if out: print(pc, py, R, w, sy, out, flush=True)
print("END", flush=True)
