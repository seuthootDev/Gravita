# T147b 방치 검사: L 0..239 1f씩, 기본 + 아이템 하나씩(무효·약화·제거). python t147b_idle.py <lay.json>
import sys, json, sim40, t147b_g as S, t147b_opt as O
l = json.load(open(sys.argv[1])); O.lane(l); bad = []
for name, q in [('base', l)] + S.item_variants(l):
    n = sum(int(sim40.run(q, [L], [L], L=L, maxf=L + S.MAXF)['res'][0] == 1) for L in range(240))
    if n: bad.append((name, n))
print('idle wins', bad or 0, 'variants', len(S.item_variants(l)) + 1)
