# T59 Stage 31 최종 검사(sim14, 1프레임 격자). 태양 정지 → 경로는 L 무관, 플레어가 L을 거른다.
# 기본 good L = WIN 길이 연속 30 또는 꾹(4차 타이밍 기준). 별 good L = 별 WIN 길이 연속 ≥ SRUN(경로가 길이로만 갈려
# 별 길이 폭이 30보다 좁다 → 10으로 잼, 스테이지 문서에 적음). 끔: 태양 중력 제거·플레어 끔·방치.
# python t59c.py "<lay>" L0 L1 [A B (기본 해법 길이)]
import sys, numpy as np, sim14 as S
from t59 import measure
from t40 import runs, longest
def good(r, need):
    c = 0
    for x in r:
        c = c + 1 if x else 0
        if c >= need: return True
    return False
lay = eval(sys.argv[1]); L0, L1 = int(sys.argv[2]), int(sys.argv[3])
m = measure(lay, L0, L1); W = m['W']; G = m['G']; Ls = m['Ls']; lens = m['lens']; F = m['F']
gl = np.array([good(r, 30) or r[-1] for r in W]); gb = np.array([good(r, 30) or r[-1] for r in W & ~G])
gs10 = np.array([good(r, 10) or r[-1] for r in W & G]); gs30 = np.array([good(r, 30) or r[-1] for r in W & G])
print('F', F, 'anyWIN L', runs(Ls, W.any(1)))
print('good L', runs(Ls, gl), 'longest', longest(Ls, gl))
print('base(no star) good', longest(Ls, gb), '| star good run10', longest(Ls, gs10), 'run30', longest(Ls, gs30))
print('hold WIN L', runs(Ls, W[:, -1]), '| idle WIN', int(W[:, 0].sum()))
print('WIN lens', runs(lens, W.any(0)), 'star lens', runs(lens, (W & G).any(0)), 'base lens', runs(lens, (W & ~G).any(0)))
print('fuel<70% WIN share', round(float((W & (lens[None, :] < 0.7 * F)).sum() / max(1, W.sum())), 3), 'star share of WIN', round(float((W & G).sum() / W.sum()), 3))
codes = {}
for i in range(len(Ls)):
    for c in m['R'][i][~W[i]]: codes[int(c)] = codes.get(int(c), 0) + 1
print('fail codes', codes)
print('flight frames WIN min/max', int((m['fr'][W] - Ls[np.nonzero(W)[0]]).min()), int((m['fr'][W] - Ls[np.nonzero(W)[0]]).max()))
sun = lay['sun'][0]
for name, l2 in (('sun gravity_off', dict(lay, sun=[dict(sun, item='gravity_off')])), ('flare off', dict(lay, sun=[dict(sun, period=0)])),
                 ('sun gravity_down', dict(lay, sun=[dict(sun, item='gravity_down')])), ('sun gravity_up', dict(lay, sun=[dict(sun, item='gravity_up')]))):
    m2 = measure(l2, L0, L1, 4)
    print(name, 'WIN', int(m2['W'].sum()), 'anyWIN L', runs(m2['Ls'], m2['W'].any(1)))
for sh in (('shield',), ('fuel_boost',)):
    m3 = measure(lay, L0, L1, 4, ship_items=sh)
    print(sh, 'anyWIN L', runs(m3['Ls'], m3['W'].any(1)), 'WIN', int(m3['W'].sum()))
