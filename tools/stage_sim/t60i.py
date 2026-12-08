# T60 배치 하나 들여다보기: B1마다 WIN A2 구간, 둘째 추진 없을 때 결과·프레임, 능력 끔 WIN 수.
# python t60i.py "<lay>" [A2 step]
import sys, numpy as np, sim14 as S
from t40 import runs
lay = eval(sys.argv[1]); st = int(sys.argv[2]) if len(sys.argv) > 2 else 2
F = int(round(lay['fuel'] * 60)); A2s = np.arange(0, 700, st)
for b in range(0, F + 1, 2):
    n = len(A2s)
    o = S.run(lay, np.zeros(n, int), np.full(n, b), A2=np.maximum(A2s, b), B2=np.full(n, 99999), maxf=1500)
    W = o['res'] == 1
    z = S.run(lay, [0], [b], maxf=1500)
    wf = o['fr'][W] if W.any() else []
    print('B1', b, 'WIN A2', runs(A2s, W), 'noP2', int(z['res'][0]), int(z['fr'][0]), 'peakheat', round(float(z['peak_heat'][0]), 2),
          'used', (round(float(o['used'][W].min()), 2), round(float(o['used'][W].max()), 2)) if W.any() else '-',
          'sprite_f', (int(o['sprite_f'][W].min()), int(o['sprite_f'][W].max())) if W.any() else '-')
# (끝) 위 표 다음: WIN 입력들의 최대 열·실패 코드 분포
