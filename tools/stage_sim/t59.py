# T59 Stage 31 정밀 측정(sim14, 1프레임 격자 L × 길이 0..F). 4차·5차 타이밍 기준:
# good L = WIN 길이 연속 30 이상 또는 끝까지 꾹 WIN. 출발 창 = good L 최장 연속. 별 good = 별 WIN 기준.
# 끔 검사: 태양 중력 제거(item gravity_off), 플레어 끔(period 0), 방치(길이 0).
# python t59.py "<lay>" L0 L1 [step]
import sys, time, numpy as np, sim14 as S
from t40 import runs, longest, good_row


def measure(lay, L0, L1, step=1, maxf=1400, **kw):
    F = int(round(lay['fuel'] * 60)); lens = np.arange(0, F + 1); Ls = np.arange(L0, L1, step)
    W = np.zeros((len(Ls), F + 1), bool); G = np.zeros_like(W); R = np.zeros_like(W, dtype=int)
    fr = np.zeros_like(R); used = np.zeros(W.shape)
    for i, L in enumerate(Ls):
        o = S.run(lay, np.full(F + 1, L), L + lens, L=int(L), maxf=int(L) + maxf, **kw)
        W[i] = o['res'] == 1; G[i] = o['got']; R[i] = o['res']; fr[i] = o['fr']; used[i] = o['used']
    gl = np.array([good_row(W[i]) for i in range(len(Ls))])
    gs = np.array([good_row(W[i] & G[i]) for i in range(len(Ls))])
    gb = np.array([good_row(W[i] & ~G[i]) for i in range(len(Ls))])
    return dict(Ls=Ls, lens=lens, W=W, G=G, R=R, fr=fr, used=used, gl=gl, gs=gs, gb=gb, F=F)


def report(lay, L0, L1, step=1):
    t = time.time(); m = measure(lay, L0, L1, step); Ls = m['Ls']; W = m['W']
    print('anyWIN', runs(Ls, W.any(1)))
    print('good', runs(Ls, m['gl']), 'longest', longest(Ls, m['gl']))
    print('hold', runs(Ls, W[:, -1]))
    print('star good', runs(Ls, m['gs']), 'longest', longest(Ls, m['gs']))
    print('base(no star) good', runs(Ls, m['gb']), 'longest', longest(Ls, m['gb']))
    print('idle wins', int(W[:, 0].sum()))
    win_lens = [(int(L), int(m['lens'][W[i]].min()), int(m['lens'][W[i]].max()), int(W[i].sum())) for i, L in enumerate(Ls) if W[i].any()]
    print('len ranges (L,min,max,count) sample', win_lens[::max(1, len(win_lens)//12)])
    fails = {}
    for i in range(len(Ls)):
        for c in m['R'][i][~W[i]]: fails[int(c)] = fails.get(int(c), 0) + 1
    print('fail codes', fails, 'sec', round(time.time() - t, 1))
    sun = lay['sun'][0]
    m_off = measure(dict(lay, sun=[dict(sun, item='gravity_off')]), L0, L1, step * 8)
    print('sun gravity off WIN', int(m_off['W'].sum()))
    m_nf = measure(dict(lay, sun=[dict(sun, period=0)]), L0, L1, step * 8)
    print('flare off: good L frac', round(float(m_nf['gl'].mean()), 2), 'anyWIN frac', round(float(m_nf['W'].any(1).mean()), 2))
    return m


if __name__ == '__main__':
    lay = eval(sys.argv[1])
    report(lay, int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]) if len(sys.argv) > 4 else 1)
