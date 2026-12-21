# T147g Stage 127 마감 배치(탐색 t147g_g2.py gen → opt → t147g_tur.py → opt, 해법 = t147g_grid.py). SOL = [출발 L, 탈출 밀기 시작, 길이, 0, 0, 출구 밀기(길 출구 뒤), 길이]
import json, copy
_L = json.loads('''{"ship": [87.2, 529.2], "v0": [169.7, 63.4], "wb": [0, 0, 1680, 756], "fuel": 0.58, "margin": 160.0, "vmax": 368.0, "planets": [{"p": [411.6, 482.6], "cls": 0, "ab": "magnetar", "spin": 1, "phase": 1.64}, {"p": [715.1, 573.4], "cls": 1, "ab": "magnetar", "strong": true, "spin": -1, "phase": 11.65}, {"p": [1417.7, 154.1], "cls": 0, "ab": "mag", "spin": 1}, {"p": [1301.1, 412.0], "cls": 0}], "turret": [{"p": [1503.7, 223.1], "kind": "shell", "aim": 162.3, "reach": 315, "period": 100, "phase": 0.95}], "wind": [{"p": [1219.5, 298.5], "size": [133, 147], "ang": -94.1, "acc": 120.0, "strong": true}], "rail": [{"pts": [[934.8, 388.5], [1075.9, 411.6], [1228.0, 319.8]]}], "G": [1590.0, 150.0]}''')
SOL = [270, 199, 24, 0, 0, 55, 9]
def base(): return copy.deepcopy(_L)
