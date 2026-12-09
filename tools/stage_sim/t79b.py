# T79 막이 행성(길이 넘어가는 산) 후보 평가: 길을 안 타고(탑승 없이) 이기는 계획 수 + 기본 표 요약.
#  사용: python t79b.py "x,y,cls" ...   (배치 = t79c.LAY + 일반 행성 하나)
import sys, numpy as np, t79c
from sim18 import run


def with_block(lay, x, y, cls):
    return dict(lay, planets=lay['planets'][:1] + [dict(p=(x, y), cls=cls)])


def bypass(lay, Ls=range(0, 180, 6)):
    N = np.arange(2, 49, 4); tot = 0
    for L in Ls:
        for a in (0, 20, 40, 60, 80, 100):
            o = run(t79c.lay_at(lay, L), np.full(len(N), a), a + N, maxf=1500)
            tot += int(((o['res'] == 1) & (o['board_f'] < 0)).sum())
        o = run(t79c.lay_at(lay, L), [0], [10**6], maxf=1500); tot += int((o['res'][0] == 1) & (o['board_f'][0] < 0))
    return tot


if __name__ == '__main__':
    Ls = np.arange(0, 180, 6)
    for s in sys.argv[1:]:
        x, y, c = map(int, s.split(',')); lay = with_block(t79c.LAY, x, y, c)
        b = bypass(lay)
        W, S, P, U, R = t79c.tab(lay, Ls)
        Wc, *_ = t79c.tab(lay, Ls, charger_on=False)
        Wd, *_ = t79c.tab(lay, Ls, item='gravity_down')
        idle = (P[:, 0] == 0) & (P[:, 1] == 0)
        g, gs = t79c.circ(W.sum(1) >= 27, Ls, 6)
        print(s, '우회 WIN', b, '| 기본 WIN', int(W.sum()), '창', g, gs, '방치', int(W[:, idle].sum()), '| 정거장 끔', int(Wc.sum()),
              '| 약화', int(Wd.sum()), '약화 방치', int(Wd[:, idle].sum()), flush=True)
