# T66 Stage 36 정밀 표(sim16, 1프레임 L × 길이 N). python t66c.py L0 L1 [ph]  → _t66/m.npz + 요약
import sys, numpy as np
from t66m import lane, measure, summary
from t40 import runs, longest
GRP = eval(sys.argv[4]) if len(sys.argv) > 4 else [28,56]
U = float(sys.argv[5]) if len(sys.argv) > 5 else 75.4
DD = float(sys.argv[6]) if len(sys.argv) > 6 else 226
PH = float(sys.argv[3]) if len(sys.argv) > 3 else 2.25
# 아래위 뒤집은 배치(오른쪽 아래 준비 패널·아이템 바가 Goal·별을 가리지 않게)
RAIL = dict(pts=[(220,178),(400,268),(560,398),(760,458),(940,408),(1010,308),(960,208)])
LAY = dict(ship=(100,178), v0=(200,0), fuel=2.0, G=(888,60), star=(850,108), rail=[RAIL], planets=[dict(p=(740,198),cls=1)],
           ast=lane(318, U, DD, 6, x0=1300-6*DD, pair=GRP, ph=PH))
# 씬과 같은 반올림 값(Stage36.tscn drift_period·drift_phase). 기본 인자(탐색 아님)면 이것을 쓴다.
PHASES = [1.5073, 1.8786, 2.25, 4.5046, 4.876, 5.2473, 7.502, 7.8733, 8.2447, 10.4993, 10.8707, 11.242,
          13.4967, 13.868, 14.2394, 16.494, 16.8654, 17.2367]
if len(sys.argv) <= 3 or __name__ != '__main__':
    LAY['ast'] = [dict(p=(-56, 318), v=(75.4, 0), period=17.9841, phase=p) for p in PHASES]
if __name__ == '__main__':
    L0, L1 = int(sys.argv[1]), int(sys.argv[2])
    m = measure(LAY, L0, L1, 1, maxf=700); summary(m)
    Ls, W, gl = m['Ls'], m['W'], m['gl']
    np.savez('_t66/m.npz', **{k: v for k, v in m.items() if isinstance(v, np.ndarray)})
    for i in range(0, len(Ls), 6):
        if W[i].any(): print(int(Ls[i]), 'WIN N', runs(m['lens'], W[i]), 'good' if gl[i] else '')
