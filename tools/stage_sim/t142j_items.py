# T142j 아이템 변형 방치 WIN: 몸체마다 능력 무효 / 약화(gravity_down) 하나씩, L 0..719 1f 입력 없이 WIN 수
import numpy as np, sim37, copy, t142j_lay as LY, time
base = LY.base(); t0 = time.time(); out = []
def tgts(l):
    for i, p in enumerate(l['planets']): yield 'planets', i, ('ability_off', 'gravity_down') if p.get('ab') else ('gravity_down',)
    for i in range(len(l['geo'])): yield 'geo', i, ('ability_off',)
    for i in range(len(l['smbh'])): yield 'smbh', i, ('ability_off', 'gravity_down')
    for i in range(len(l['storm'])): yield 'storm', i, ('ability_off',)
for key, i, items in tgts(base):
    for it in items:
        l = copy.deepcopy(base); l[key][i]['item'] = it
        n = sum(sim37.run(l, [10**6], [10**6], L=L, maxf=L + 2700)['res'][0] == 1 for L in range(0, 720, 1))
        out.append((key, i, it, n)); print(key, i, l[key][i]['p'], it, 'idle wins', n, round(time.time() - t0), flush=True)
