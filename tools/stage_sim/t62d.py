# T62 후보 하나의 세부: 해법 궤적 정보(태양 최근접, 사용 연료, 열, 비행), B1 전체 요약, 끔 검사, 아이템 비교.
import os, sys, numpy as np
import t62c, sim14 as S
from t62c import lay, table


def info(l, b1, a2, ln, **kw):
    o = S.run(l, [0], [b1], A2=np.array([a2]), B2=np.array([a2 + ln]), maxf=1500, trace=True, **kw)
    sx, sy = l['sun'][0]['p']; tr = o['tr']
    ds = [np.hypot(float(t[0][0]) - sx, float(t[1][0]) - sy) for t in tr]
    return dict(res=int(o['res'][0]), fr=int(o['fr'][0]), used=round(float(o['used'][0]), 2), heat=round(float(o['peak_heat'][0]), 2),
                sunmin=round(min(ds)), sprite_f=int(o['sprite_f'][0]), peak=round(float(o['peak'][0])), got=bool(o['got'][0]))


def summary(l, b1s, **kw):
    for b1 in b1s:
        A2, Ln, o = table(l, b1, **kw); W = o['res'] == 1
        a2u = np.unique(A2); good = np.array([W[(A2 == a) & (Ln != 999)].sum() >= 3 for a in a2u])
        print(f'B1 {b1}: WIN {W.sum()} hold {int((W & (Ln == 999)).sum())} good A2 runs',
              [(int(a2u[s]), int(a2u[e])) for s, e in t62c.runs(good)], flush=True)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'sum': summary(lay(), [int(x) for x in sys.argv[2].split(',')])
    if mode == 'info':
        for a in sys.argv[2:]:
            b1, a2, ln = map(int, a.split(',')); print(a, info(lay(), b1, a2, ln))
    if mode == 'items':
        b1 = int(sys.argv[2])
        for tgt, it in [('-', None), ('sun', 'gravity_down'), ('sun', 'gravity_off'), ('sun', 'gravity_invert'), ('sprite', 'gravity_down'),
                        ('sprite', 'gravity_off'), ('sprite', 'gravity_invert'), ('sprite', 'ability_off'), ('sun', 'gravity_up')]:
            print(tgt, it, end=' '); summary(lay(it, tgt), [b1])
        for si in ('fuel_boost', 'shield'):
            print(si, end=' '); summary(lay(), [b1], ship_items=(si,))
