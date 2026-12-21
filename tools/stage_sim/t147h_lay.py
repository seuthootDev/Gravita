# T147h Stage 128 마감 배치(탐색 t147h_g.py gen 1 → opt 2 → opt 3 → re 21·41 → opt 51·61·71 → 전체 y + 70). SOL = [출발 L, 밀기 1 시작, 길이, 쉼, 밀기 2 길이]
import json, copy
_L = json.loads('''{"ship": [110.9, 550.1], "v0": [194.8, 77.9], "wb": [0, 0, 1680, 756], "fuel": 0.58, "margin": 160.0, "vmax": 355.0, "planets": [{"p": [257.6, 502.1], "cls": 0, "ab": "blue", "dir": 90.2}, {"p": [829.5, 526.2], "cls": 0, "ab": "mag", "strong": true, "spin": 1, "tail": 232.9}, {"p": [1407.2, 136.8], "cls": 0, "ab": "mag", "spin": -1}, {"p": [1411.0, 348.1], "cls": 1}], "sun": [{"p": [1179.6, 550.5], "strong": true, "period": 2.5, "on": 0.73, "phase": 3.45}], "turret": [{"p": [1023.1, 282.2], "kind": "tanker", "aim": 180.7, "reach": 434, "period": 300, "phase": 2.46}], "G": [1565.8, 184.0]}''')
SOL = [150, 101, 35, 94, 6]
STAR = (1486.0, 164.0); STAR_SOL = [132, 86, 13, 47, 36]; ITEM_SOL = [264, 103, 4, 15, 37]  # 아이템 = 행성 M 중력 약화
def base(): return copy.deepcopy(_L)
