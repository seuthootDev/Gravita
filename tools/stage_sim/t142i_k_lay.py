# T142i Stage 119 확정 배치(3판 t142i_k_13.json[2] + 연료 0.93). base() = 시뮬 배치, REF = 기본 해법 (L, a1, N1, A2 절대, N2)
import json, copy
_l = json.load(open(__file__.replace('t142i_k_lay.py', 't142i_k_13.json'), encoding='utf-8'))[2]
for k_ in ('band', 'phb'): _l.pop(k_, None)
_l['fuel'] = 0.93
REF = list(_l['ref'])
def base(): return copy.deepcopy(_l)
