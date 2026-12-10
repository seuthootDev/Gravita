# T95 Plain 자리 훑기: env T95 배치의 행성 1(Plain)을 cls·위치 바꿔 기본 vs 중력 강화(지름길) 비교. 인자 = cls dx dy 목록 "c,dx,dy;..."
import os, sys, json, numpy as np
os.environ.setdefault('LST', '12'); os.environ.setdefault('AST', '8')
import t95x
from t95x import tab, with_item, circ
LAY = json.loads(os.environ['T95'])
for it in sys.argv[1].split(';'):
    c, dx, dy = (int(v) for v in it.split(','))
    p0 = LAY['planets'][1]['p']; lay = json.loads(json.dumps(LAY)); lay['planets'][1] = dict(cls=c, p=[p0[0] + dx, p0[1] + dy])
    W, S, R, FR, U = tab(lay); Wu, *_ = tab(with_item(lay, 1, 'gravity_up'))
    st = t95x.Ls[1] - t95x.Ls[0]; g = circ(W.any((1, 2)), t95x.Ls)[0]*st; gu = circ(Wu.any((1, 2)), t95x.Ls)[0]*st
    inw = W.any((1, 2)); ratio = W[inw][:, :, 1:].mean() if inw.any() else 0
    print(f'{c},{dx},{dy} 창 {g} WIN {int(W.sum())} 방치 {int(W[:, :, 0].sum())} 꾹 {int(W[:, :, -1].sum())} 비율 {ratio:.2f} | 강화 창 {gu} WIN {int(Wu.sum())} 방치 {int(Wu[:, :, 0].sum())}', flush=True)
