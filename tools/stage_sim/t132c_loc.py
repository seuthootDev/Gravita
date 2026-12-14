# T132c 해법 주변 표(1프레임 단위). L은 sim 호출마다 하나라 L별로 나눠 돈다.
import numpy as np, sim33, t132c_lay as T
F = 0.4
T.TANKER = dict(p=(1160.0, 575.0), kind='tanker', aim=16.7, reach=260.0, period=300, phase=0.0)
T.SEAL = dict(p=(1130.0, 566.0), kind='shell', aim=16.7, reach=290.0, period=240, phase=0.0)
KEYS = ('res', 'fr', 'cap_n', 'seal_n', 'peak_heat', 'used', 'warped', 'got')
def run(l, L, n0, a, n1, w, n2, c=5, maxf=1400):
    sh = np.broadcast(L, n0, a, n1, w, n2).shape
    L, n0, a, n1, w, n2 = (np.broadcast_to(np.asarray(v), sh).ravel() for v in (L, n0, a, n1, w, n2))
    out = {k: np.zeros(len(L), float if k in ('peak_heat', 'used') else int) for k in KEYS}
    for Lv in np.unique(L):
        m = L == Lv
        r = sim33.run(l, Lv+n0[m], Lv+n0[m]*0+Lv+n0[m]-Lv, A2=Lv+a[m], B2=Lv+a[m]+n1[m], A3=Lv+w[m]+c, B3=Lv+w[m]+c+n2[m], L=int(Lv), maxf=int(Lv)+maxf) if False else \
            sim33.run(l, Lv+0*n0[m], Lv+n0[m], A2=Lv+a[m], B2=Lv+a[m]+n1[m], A3=Lv+w[m]+c, B3=Lv+w[m]+c+n2[m], L=int(Lv), maxf=int(Lv)+maxf)
        for k in KEYS: out[k][m] = r[k]
    return out
