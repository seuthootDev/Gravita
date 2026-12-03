import sys, itertools, numpy as np
from goalmap7 import main
PL = {0: (2.7e6, 200, 60, 40), 1: (6.75e6, 240, 60, 50)}
for pc, R, w in itertools.product((0, 1), (200, 240), (0.5, -0.5, 0.7)):
    s, r, md, b = PL[pc]
    lay = {"ship": [90, 450], "v0": [50, 0], "fuel": 2.0,
           "planet": {"p": [600, 240], "s": s, "r": r, "md": md, "b": b},
           "moon": {"c": [600, 240], "R": R, "w": w, "phase": 4.58159, "s": 1.1e6, "r": 130, "md": 40},
           "gapmin": 120, "Lstep": 8, "linemin": 60, "lenr": [0, 121, 8], "cheap": 0.5}
    print(pc, R, w, main(lay, 3), flush=True)
