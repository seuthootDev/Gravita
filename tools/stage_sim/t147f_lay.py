# T147f Stage 126 마감 배치(탐색 t147f_g.py seed 2 → 3, 레이저 주기 2초·위상은 창 37%가 한 덩이가 되게). SOL = [출발 L, 밀기 1 시작, 길이, 쉼, 밀기 2 길이]
import copy
_L = {"ship": (108.7, 231.1), "v0": (206.3, -22.5), "wb": (0, 0, 1600, 756), "fuel": 0.4, "margin": 160.0, "vmax": 353.0,
      "planets": [{"p": (561.3, 285.4), "cls": 0, "ab": "sprite", "strong": True, "fan": 283.0}, {"p": (985.9, 659.1), "cls": 0, "ab": "fire", "strong": True},
                  {"p": (1303.0, 588.5), "cls": 1, "ab": "sprite", "fan": 128.9}, {"p": (1276.2, 260.3), "cls": 1}],
      "pulsar": [{"p": (1063.4, 327.1), "on": 1.0, "off": 1.0, "phase": 0.67, "strong": True}],
      "turret": [{"p": (421.4, 333.2), "kind": "laser", "aim": -105.0, "reach": 444, "period": 120, "phase": 1.4}],
      "G": (1478.5, 571.9), "cs": {"x": 330.8, "tilt": 6.5, "up": 1, "ph": 0.35}}
SOL = [104, 25, 22, 38, 21]
def base(): return copy.deepcopy(_L)
