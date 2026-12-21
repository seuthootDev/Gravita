# T147c 방치 검사: L 0..719 1f씩, 기본 + 아이템 하나씩(무효·약화·제거). python t147c_idle.py <lay.json>
import sys, json, numpy as np, sim40, t147c_g as S
l = json.load(open(sys.argv[1])); bad = []; Ls = np.arange(S.PER)
for name, q in [('base', l)] + S.item_variants(l):
    n = 0
    for L in Ls: n += int(sim40.run(q, [L], [L], L=int(L), maxf=int(L) + S.MAXF)['res'][0] == 1)
    if n: bad.append((name, n))
print('idle wins', bad or 0, 'variants', len(S.item_variants(l)) + 1)
