# T147a 후보 평가: evals(격자 ST) + 아이템 변형 방치 WIN(L 1f씩) 전부. python t147a_ev.py <json> [idx]
import sys, json, time, numpy as np, t147a_g as S
J = json.load(open(sys.argv[1])); i = int(sys.argv[2]) if len(sys.argv) > 2 else 0
l = J[i][1] if isinstance(J, list) and isinstance(J[0], list) else J
t0 = time.time(); print('evals', S.evals(l), round(time.time() - t0), flush=True)
print('idle base', S.idle_wins(l))
for k, q in S.item_variants(l): print('idle', k, S.idle_wins(q, 2), flush=True)
print('sec', round(time.time() - t0))
