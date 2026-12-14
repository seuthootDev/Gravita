# T132c 전체 사슬 표: 출발 L, 시작 밀기 [L, L+n0], 떠나기 [L+a, L+a+n1], 출구 뒤 [w+c, w+c+n2] (w = 출구 도착 frame)
import numpy as np, sim33, t132c_lay as T
def first(l, L=0, n0s=range(14, 31, 2), As=range(190, 291, 2), n1s=range(12, 45, 2), maxf=1000):
    P = np.array([(n0, a, n1) for n0 in n0s for a in As for n1 in n1s])
    r = sim33.run(l, L+0*P[:, 0], L+P[:, 0], A2=L+P[:, 1], B2=L+P[:, 1]+P[:, 2], L=L, maxf=L+maxf, trace=True)
    tr = r['tr']; Xs = np.array([t[0] for t in tr]); Ys = np.array([t[1] for t in tr])
    hit = np.hypot(Xs-T.X[0], Ys-T.X[1]) < 3
    wf = np.where(hit.any(0), hit.argmax(0) + L, -1)
    S = l['sun'][0]['p']; ds = np.hypot(Xs-S[0], Ys-S[1])
    for i in np.where(wf >= 0)[0]:
        if ds[:wf[i]-L, i].min() > 150: wf[i] = -1      # 태양 플레어 영역을 안 지난 길은 뺌
    return P, wf, r
def full(l, P, wf, L=0, cs=(0, 12, 24, 36), n2s=range(2, 37, 2), maxf=1600):
    k = np.where(wf >= 0)[0]
    Q = np.array([(i, c, n2) for i in k for c in cs for n2 in n2s])
    if not len(Q): return Q, None
    p = P[Q[:, 0]]; w = wf[Q[:, 0]]
    r = sim33.run(l, L+0*p[:, 0], L+p[:, 0], A2=L+p[:, 1], B2=L+p[:, 1]+p[:, 2], A3=w+Q[:, 1], B3=w+Q[:, 1]+Q[:, 2], L=L, maxf=L+maxf)
    return Q, r
if __name__ == '__main__':
    import sys
    for F in (1.0, 0.6):
        l = T.lay(fuel=F, sun=dict(T.SUN, period=0))
        P, wf, r1 = first(l)
        Q, r = full(l, P, wf)
        w = r['res'] == 1
        print('F', F, 'warp', int((wf >= 0).sum()), '/', len(P), 'win', int(w.sum()), '/', len(Q), 'win ctrl', len(set(Q[w, 0].tolist())))
        if w.any():
            pw = P[Q[w, 0]]
            print('  n0', sorted(set(pw[:, 0].tolist())), 'a', pw[:, 1].min(), pw[:, 1].max(), 'n1', pw[:, 2].min(), pw[:, 2].max(), 'n2', Q[w, 2].min(), Q[w, 2].max())
