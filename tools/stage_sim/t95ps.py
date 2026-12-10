# T95 폭풍 자리·반경 훑기(env T95): 인자 "dx,dy,r;..." → 기본 창·WIN·방치·비율 + 폭풍 무효·늘 초록 WIN + 행성1 강화 배.
import os, sys, json, numpy as np
os.environ.setdefault('LST', '12'); os.environ.setdefault('AST', '8')
import t95x
from t95x import tab, with_item, circ
LAY = json.loads(os.environ['T95']); st = t95x.Ls[1] - t95x.Ls[0]
for it in sys.argv[1].split(';'):
    dx, dy, r = (int(v) for v in it.split(','))
    g0 = LAY['geo'][0]; lay = dict(LAY, geo=[dict(g0, p=[g0['p'][0] + dx, g0['p'][1] + dy], r=r)])
    d = np.hypot(lay['G'][0] - lay['geo'][0]['p'][0], lay['G'][1] - lay['geo'][0]['p'][1]) - r
    W, *_ = tab(lay)
    if W.sum() == 0: print(f'{it} 여유 {d:.0f} WIN 0', flush=True); continue
    Wo, *_ = tab(dict(lay, geo=[dict(lay['geo'][0], item='ability_off')])); Wg, *_ = tab(dict(lay, geo=[dict(lay['geo'][0], flip=100.0, phase=0.0)]))
    Wu, *_ = tab(with_item(lay, 1, 'gravity_up'))
    inw = W.any((1, 2)); ratio = W[inw][:, :, 1:].mean()
    print(f'{it} 여유 {d:.0f} 창 {circ(inw, t95x.Ls)[0]*st} WIN {int(W.sum())} 방치 {int(W[:, :, 0].sum())} 비율 {ratio:.2f} | 무효 {int(Wo.sum())} 초록창 {circ(Wg.any((1, 2)), t95x.Ls)[0]*st} | 강화 배 {Wu.sum()/W.sum():.2f}', flush=True)
