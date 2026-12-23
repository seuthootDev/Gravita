# T152h C22(기본 출발 ≤ 300f): 배치 자리는 그대로, 박자(마그네타·거대 플레어 sgr phase, 급유선 phase, 불안정 웜홀 ph)를 D프레임 앞당김
# → 옛 L의 모든 입력 = 새 L - D와 같은 결과(PER 3600 주기). python t152h_shift.py → t152h_b7s.json + 같은지 검사.
import json, copy, numpy as np, t152h_fast as F
D = 1756; PER = 3600
o, l, S = json.load(open('t152h_b7.json'))[0]; n = copy.deepcopy(l)
for p in n['planets']:
    if 'phase' in p: p['phase'] = round(((p['phase']*60 + D) % PER)/60, 6)
for t in n['turret']: t['phase'] = round(((t['phase']*60 + D) % PER)/60, 6)
for w in n['worm']:
    if 'ph' in w: w['ph'] = int((w['ph'] + D) % w.get('per', 240))
json.dump([(o, n, S)], open('t152h_b7s.json', 'w'))
r = np.random.default_rng(0); m = 20000; L = r.integers(0, PER, m); X = [r.integers(0, 150, m), r.integers(1, 32, m), r.integers(0, 300, m), r.integers(1, 60, m)]
a = F.run(dict(l, star=(1036., 252.)), L, *X, maxf=1000); b = F.run(dict(n, star=(1036., 252.)), (L - D) % PER, *X, maxf=1000)
print('phases', [p.get('phase') for p in n['planets']], [t['phase'] for t in n['turret']], [w.get('ph') for w in n['worm']])
print('diff res', int((a['res'] != b['res']).sum()), 'fr', int((a['fr'] != b['fr']).sum()), 'got', int((a['got'] != b['got']).sum()), 'wins', int((a['res'] == 1).sum()), '/', m)
