# T132i Stage 99 배치(탐색용, 씬 값과 같게 유지). 두 갈래: 지자기 폭풍 색 → 위(얼음 + 급유선) / 아래(화염 + 붉은 요정) → FRB → 행성 L → Goal
import numpy as np, sim33
W_, H_ = 1600, 756
BASE = dict(ship=(90.0, 378.0), v0=(110.0, 0.0), wb=(0, 0, W_, H_), fuel=0.8, margin=160.0, vmax=600.0,
            geo=[dict(p=(330.0, 378.0), r=90.0, flip=1.5, phase=0.0)],
            planets=[dict(p=(700.0, 150.0), cls=1, ab='ice'), dict(p=(640.0, 640.0), cls=0, ab='fire'),
                     dict(p=(860.0, 600.0), cls=1, ab='sprite', fan=-90.0), dict(p=(1080.0, 378.0), cls=0, ab='frb', phase=0.0),
                     dict(p=(1330.0, 420.0), cls=2)],
            turret=[dict(kind='tanker', p=(820.0, 40.0), aim=110.0, reach=300.0, period=300, phase=0.0)],
            G=(1480.0, 200.0))
def run(l, L, N1, A2, N2, **kw):
    L = np.atleast_1d(L); N1 = np.atleast_1d(N1); A2 = np.atleast_1d(A2); N2 = np.atleast_1d(N2)
    # 출발 L은 run마다 하나 → 호출자가 L별로 묶어 부름
    return sim33.run(l, L + 0*N1, L + N1, L=int(L[0]), A2=L + A2, B2=L + A2 + N2, maxf=int(L[0]) + kw.pop('maxf', 1500), **kw)
def xy(l, L, N1=0, A2=0, N2=0, maxf=1500):
    q = sim33.run(l, [L], [L + N1], L=L, A2=[L + A2], B2=[L + A2 + N2], maxf=L + maxf, trace=True)
    return q, np.array([[t[0][0], t[1][0]] for t in q['tr']])
