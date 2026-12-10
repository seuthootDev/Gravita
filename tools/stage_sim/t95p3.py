# T95 셋째 Plain 자리 훑기: env T95 배치에 행성(cls, x, y)을 더해 기본 vs 그 행성 중력 강화 비교. 인자 = "c,x,y;..."
import os, sys, json, numpy as np
os.environ.setdefault('LST', '12'); os.environ.setdefault('AST', '8')
import t95x
from t95x import tab, with_item, circ
LAY = json.loads(os.environ['T95']); st = t95x.Ls[1] - t95x.Ls[0]
for it in sys.argv[1].split(';'):
    c, x, y = (int(v) for v in it.split(','))
    lay = json.loads(json.dumps(LAY)); lay['planets'].append(dict(cls=c, p=[x, y])); k = len(lay['planets']) - 1
    W, *_ = tab(lay)
    if W.sum() == 0: print(f'{c},{x},{y} 기본 WIN 0', flush=True); continue
    Wu, *_ = tab(with_item(lay, k, 'gravity_up'))
    g = circ(W.any((1, 2)), t95x.Ls)[0]*st; gu = circ(Wu.any((1, 2)), t95x.Ls)[0]*st
    inw = W.any((1, 2)); ratio = W[inw][:, :, 1:].mean()
    print(f'{c},{x},{y} 창 {g} WIN {int(W.sum())} 방치 {int(W[:, :, 0].sum())} 꾹 {int(W[:, :, -1].sum())} 비율 {ratio:.2f} | 강화 창 {gu} WIN {int(Wu.sum())} 방치 {int(Wu[:, :, 0].sum())} 배 {Wu.sum()/W.sum():.2f}', flush=True)
