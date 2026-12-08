# T60 Stage 32 최종 검사(sim14, 1프레임 격자). 입력 = 첫 추진 [0, B1] × 둘째 추진 [A2, A2 + L2].
# B1마다 WIN A2 최장 연속(L2 = 끝까지 / 고정 길이), 별 WIN 같은 방식, 둘째 추진 없을 때 결과(머물면 HEAT),
# 끔: 능력 무효(아이템 ability_off) · 요정 중력 제거 · 중력 끔 + 연료 다 씀 · 방치. python t60f.py "<lay>" B1 A2 L2
import sys, numpy as np, sim14 as S
from t40 import runs, longest
lay = eval(sys.argv[1]); bb, ba, bl = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
F = int(round(lay['fuel'] * 60)); A2s = np.arange(100, 700); CODE = {0: 'TIMEOUT', 1: 'WIN', 2: 'PLANET', 4: 'MAP_OUT', 8: 'HEAT'}
def row(l2, b, **kw):
    n = len(A2s); o = S.run(lay, np.zeros(n, int), np.full(n, b), A2=A2s, B2=A2s + l2, maxf=1500, **kw)
    return o['res'] == 1, o['got'], o
tot = 0; star = 0; lens = {}
for b in range(0, F + 1):
    z = S.run(lay, [0], [b], maxf=1500)
    out = []
    for l2 in (99999, 24, 20, 16):
        W, G, o = row(l2, b)
        tot += W.sum(); star += (W & G).sum()
        lw = longest(A2s, W); ls = longest(A2s, W & G)
        out.append((l2 if l2 < 99999 else 'hold', lw, ls))
    print('B1', b, 'noP2', CODE[int(z['res'][0])], int(z['fr'][0]), '|', out)
print('star share of WIN', round(star / max(1, tot), 2))
pl = lay['planets'][0]
for name, kw, l2 in (('ability_off item', dict(), dict(lay, planets=[dict(pl, item='ability_off')])),
                     ('sprite gravity_off', dict(), dict(lay, planets=[dict(pl, item='gravity_off')])),
                     ('gravity_down', dict(), dict(lay, planets=[dict(pl, item='gravity_down')])),
                     ('gravity_up', dict(), dict(lay, planets=[dict(pl, item='gravity_up')])),
                     ('shield', dict(ship_items=('shield',)), lay), ('fuel_boost', dict(ship_items=('fuel_boost',)), lay)):
    w = 0; Fb = int(round(l2['fuel'] * 60 * (1.5 if 'fuel_boost' in kw.get('ship_items', ()) else 1)))
    for b in range(0, Fb + 1, 2):
        n = len(A2s); o = S.run(l2, np.zeros(n, int), np.full(n, b), A2=A2s, B2=np.full(n, 99999), maxf=1500, **kw)
        w += int((o['res'] == 1).sum())
    print(name, 'WIN (B1 step 2 × A2, hold)', w)
o = S.run(dict(lay), [0], [F], grav=False, maxf=1500); print('gravity off + all fuel:', CODE.get(int(o['res'][0])))
o = S.run(lay, [0], [0], maxf=1500); print('idle:', CODE.get(int(o['res'][0])), int(o['fr'][0]))
o = S.run(lay, [0], [bb], A2=np.array([ba]), B2=np.array([ba + bl]), maxf=1500)
print('BASE', CODE[int(o['res'][0])], 'fr', int(o['fr'][0]), 'used', round(float(o['used'][0]), 3), 'star', bool(o['got'][0]),
      'peak_heat', round(float(o['peak_heat'][0]), 2), 'sprite_f', int(o['sprite_f'][0]), 'peak v', round(float(o['peak'][0])))
o = S.run(dict(lay, planets=[dict(pl, item='ability_off')]), [0], [bb], A2=np.array([ba]), B2=np.array([ba + bl]), maxf=1500)
print('BASE ability_off', CODE.get(int(o['res'][0])), int(o['fr'][0]))
