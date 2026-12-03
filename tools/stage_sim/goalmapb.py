# T15b: Goal 후보 지도. 추진 창(한 번) 궤적을 뽑아 각 Goal 후보에 처음 닿는 창들을 센다.
# score: 연료 lo~hi% 창 수(별 통과 포함 여부 따로), cheap(<lo%) 또는 IDLE이 닿으면 탈락.
import numpy as np, simb
def traces(lay, L=0, amax=None, step=4, lens=None, maxf=1200, sub=2):
    amax = amax or L+400; lens = lens or range(6, int(lay['fuel']*60)+1, step)
    AA, LL = np.meshgrid(np.arange(L, amax, step), np.array(list(lens)))
    A = np.concatenate([[0], AA.ravel()]); B = np.concatenate([[0], A[1:]+LL.ravel()])  # 0번 = IDLE
    lay2 = dict(lay); lay2['G'] = None
    res, fr, fuel, got, tr = simb.run(lay2, L, A, B, maxf=maxf, trace=True, goal=None)
    X = np.array([t[0] for t in tr[::sub]]); Y = np.array([t[1] for t in tr[::sub]])  # (T, n)
    T = np.arange(len(X))[:, None]*sub
    alive = T < np.where(res > 0, fr, 10**9)[None, :]
    return A, B, 1-fuel/lay['fuel'], X, Y, alive
def goalmap(lay, goals, L=0, lo=40, hi=85, **kw):
    A, B, u, X, Y, alive = traces(lay, L, **kw)
    out = []
    for g in goals:
        hit = (alive & (np.hypot(X-g[0], Y-g[1]) < 44)).any(0)
        if hit[0]: continue
        if (hit & (u < lo/100)).any(): continue
        ok = hit & (u >= lo/100) & (u <= hi/100)
        if ok.sum(): out.append((int(ok.sum()), g, float(np.median(u[ok]))))
    out.sort(key=lambda t: -t[0]); return out
