import sys, json, numpy as np
from t158b_opt import *
o, l, _ = json.load(open(sys.argv[1]))[0]
def runs(h):  # 연속 참 구간 길이(주기 둘레)
    h = np.asarray(h, bool)
    if h.all(): return [len(h)]
    k = int(np.argmin(h)); h = np.roll(h, -k); out = []; c = 0
    for v in h:
        if v: c += 1
        elif c: out.append(c); c = 0
    if c: out.append(c)
    return out
LL = np.arange(PER)
for m in (1, 2):
    w = go(pl(l), [LL, 0, 0], m)['res'] == 17; print('layer', m, 'win', round(w.mean(), 3), 'bands', runs(w), 'first L', int(np.argmax(w)))
w, A, N = l3(l); Lw = w.any(1); print('l3 Lw', Lw.mean(), 'L bands(step4)', runs(Lw))
i, j = np.where(w); k_ = pushin(l, *traces(pl(l), LS[i], A[j], N[j])[1:], A[j], N[j]); i, j = i[k_], j[k_]; best = None  # 둘째 바퀴: 꼬리 안 밀기 해법만
for ii, jj in zip(i, j):
    L0, a0, n0 = int(LS[ii]), int(A[jj]), int(N[jj]); P = []
    for d in range(-9, 10): P += [(L0 + d, a0, n0), (L0, max(0, a0 + d), n0), (L0, a0, max(1, n0 + d))]
    P = V_(P).T; P[0] %= PER; r_ = (go(pl(l), list(P), 3)['res'] == 1).reshape(19, 3).T
    bw = []
    for h in r_:
        a_ = b_ = 9
        while a_ > 0 and h[a_-1]: a_ -= 1
        while b_ < 18 and h[b_+1]: b_ += 1
        bw.append(b_ - a_ + 1)
    if best is None or min(bw) > min(best[0]): best = (bw, (L0, a0, n0))
print('l3 best bands', best, 'fuel', best[1][2]/tk(l, 3))
