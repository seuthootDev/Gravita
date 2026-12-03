import sys, itertools, numpy as np
from goalmap7 import main
for R, w, v, sy in itertools.product((200, 170), (-0.5, -0.4), (50, 80), (450, 520)):
    lay = {"ship": [90, sy], "v0": [v, 0], "fuel": 2.0,
           "planet": {"p": [600, 240], "s": 2.7e6, "r": 200, "md": 60, "b": 40},
           "moon": {"c": [600, 240], "R": R, "w": w, "phase": 4.58159, "s": 1.1e6, "r": 130, "md": 40},
           "gapmin": 120, "Lstep": 8, "linemin": 60, "lenr": [0, 121, 8], "cheap": 0.5}
    print(R, w, v, sy, main(lay, 2), flush=True)
