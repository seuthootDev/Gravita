import sys, numpy as np
from goalmap7 import main
PL = {0: (2.7e6, 200, 60, 40), 1: (6.75e6, 240, 60, 50)}
for pc in (0, 1):
  for w in (0.3,):
    for gap, cheap in ((90, 0.0), (200, 0.0), (90, 0.5)):
      s, r, md, b = PL[pc]
      lay = {"ship": [90, 450], "v0": [50, 0], "fuel": 2.0,
             "planet": {"p": [600, 240], "s": s, "r": r, "md": md, "b": b},
             "moon": {"c": [600, 240], "R": 190, "w": w, "phase": 4.58159, "s": 1.1e6, "r": 130, "md": 40},
             "gapmin": gap, "Lstep": 12, "linemin": 60, "lenr": [0, 121, 8], "cheap": cheap}
      print(pc, w, gap, cheap, main(lay, 3), flush=True)
