# T15b: Stage 7 배치 탐색(등급 고정 값). 행성 등급 × 달 위치/속도. goalmap7 필터 그대로.
import sys, numpy as np
from goalmap7 import main
PL = {0: (2.7e6, 200, 60, 40), 1: (6.75e6, 240, 60, 50)}
MOON_L = (1.1e6, 130, 40)
for pc in (0, 1):
  for R in (190, 220):
    for w in (0.3, 0.4):
      s, r, md, b = PL[pc]
      lay = {"ship": [90, 450], "v0": [50, 0], "fuel": 2.0,
             "planet": {"p": [600, 240], "s": s, "r": r, "md": md, "b": b},
             "moon": {"c": [600, 240], "R": R, "w": w, "phase": 4.58159, "s": MOON_L[0], "r": MOON_L[1], "md": MOON_L[2]},
             "gapmin": 200, "Lstep": 12, "linemin": 60, "lenr": [0, 121, 8], "cheap": 0.5}
      print(pc, R, w, main(lay, 3), flush=True)
