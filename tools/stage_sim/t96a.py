# T96 Stage 55 탐색 1단계: 길(은하수) + 마그네타 하나 기본 틀에서 N1(길 위 밀기 길이)별 길 모양 보기.
import sys, json, numpy as np
from sim21 import run
lay = dict(fuel=1.0, ship=[100, 780], v0=[180, 0], wb=[0, 0, 1600, 900], vmax=410,
           rail=[dict(pts=[(220, 780), (420, 750), (560, 640), (680, 560)])],
           planets=[dict(cls=0, p=[860, 420], ab='magnetar', spin=-1, phase=0.0)], G=[1500, 100])
if len(sys.argv) > 1: lay.update(json.loads(sys.argv[1]))
Ns = np.arange(0, 61, 6)
o = run(lay, np.zeros(len(Ns), int), Ns, L=0, maxf=900, trace=True, shift=np.full(len(Ns), 150))
tr = o['tr']
for i, n in enumerate(Ns):
    pts = [(int(t[0][i]), int(t[1][i])) for t in tr[::30]]
    print(n, 'res', o['res'][i], 'fr', o['fr'][i], 'board', o['board_f'][i], 'exit', o['exit_f'][i], 'mgr', o['mgr_f'][i], pts[:20])
