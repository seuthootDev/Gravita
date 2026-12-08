# T61 Stage 33 정밀 검사(sim14, 1프레임 격자 L × 길이 0..F, 폭풍 포함 전체 시뮬). 4차·5차 타이밍 기준.
# 창 = good L(WIN 길이 연속 30 또는 꾹) 최장 연속, 길이 폭 = L마다 WIN 길이 수 최댓값.
# 끔·아이템: 폭풍 제거, 태양 중력 제거·약화·강화·역중력, 보호막, 연료 1.5배.
# python t61c.py "<lay>" L0 L1 [step]
import sys, numpy as np
from t59 import measure
from t40 import runs, longest


def width(m, mask=None):
    W = m['W'] if mask is None else m['W'] & mask
    return int(W.sum(1).max()) if W.any() else 0


def line(name, m):
    Ls = m['Ls']; st = Ls[1] - Ls[0] if len(Ls) > 1 else 1
    lg = longest(Ls, m['gl'])
    win = (lg[1] - lg[0] + st) if lg else 0
    print(f"{name:18s} window {win:4d} {lg} width {width(m):3d} anyWIN-L {runs(Ls, m['W'].any(1))[:4]} hold {int(m['W'][:, -1].sum())} WIN {int(m['W'].sum())}")
    return win


if __name__ == '__main__':
    lay = eval(sys.argv[1]); L0, L1 = int(sys.argv[2]), int(sys.argv[3]); step = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    m = measure(lay, L0, L1, step); Ls = m['Ls']; W = m['W']; G = m['G']; lens = m['lens']
    line('base', m)
    lg = longest(Ls, m['gs']); lb = longest(Ls, m['gb'])
    print('star good', lg, 'width', width(m, G), '| base(no star) good', lb, 'width', width(m, ~G))
    print('WIN lens', runs(lens, W.any(0)), 'star lens', runs(lens, (W & G).any(0)))
    print('idle WIN', int(W[:, 0].sum()), '| L<30 WIN', int(W[Ls < 30].sum()) if (Ls < 30).any() else '-')
    codes = {}
    for i in range(len(Ls)):
        for c in m['R'][i][~W[i]]: codes[int(c)] = codes.get(int(c), 0) + 1
    print('fail codes', codes, '| fuel<70% share', round(float((W & (lens[None, :] < 0.7 * m['F'])).sum() / max(1, W.sum())), 3))
    fl = m['fr'][W] - Ls[np.nonzero(W)[0]]
    if len(fl): print('flight frames', int(fl.min()), int(fl.max()))
    sun = lay['sun'][0]; s2 = max(step, 2)
    line('storm removed', measure(dict(lay, storm=[]), L0, L1, s2))
    for it in ('gravity_off', 'gravity_down', 'gravity_up', 'gravity_invert'):
        line('sun ' + it, measure(dict(lay, sun=[dict(sun, item=it)]), L0, L1, s2))
    for sh in ('shield', 'fuel_boost'):
        line(sh, measure(lay, L0, L1, s2, ship_items=(sh,)))
    line('no gravity', measure(lay, L0, L1, s2 * 4, grav=False))
