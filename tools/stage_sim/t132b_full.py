# 전체 배치(레이저 포함) 이긴 판 궤적 모으기 → 소행성 후보를 궤적으로 빠르게 평가
import sys, time, numpy as np, sim33, t132b_lay as T
dy = 250
T.SHIP = (100.0, 450.0); T.V0 = (150.0, 0.0)
BASE = dict(geo={'p': (501.8, 504.7), 'r': 80.2, 'flip': 1.09, 'phase': 0.0}, bh=(766.4, 639.4), big={'p': (1025.1, 423.8), 'cls': 2},
            laser=dict(p=(40.0, 450.0), aim=0.0, reach=330.0, period=240, phase=0.0), G=(1280.0, 440.0))
def collect(l, Lstep=13, Lmax=3120, N1s=range(0, 25, 4), D2s=range(60, 261, 40), N2s=range(0, 75, 2)):
    rows = []; XS = []; YS = []; FS = []; IDs = []; k = 0; tot = 0
    for L in range(0, Lmax, Lstep):
        P = np.array([(L, n1, d2, n2) for n1 in N1s for d2 in D2s for n2 in N2s])
        r = sim33.run(l, L+10+0*P[:, 0], L+10+P[:, 1], A2=L+P[:, 2], B2=L+P[:, 2]+P[:, 3], L=L, maxf=L+900)
        tot += len(P)
        w = np.where(r['res'] == 1)[0]
        if not len(w): continue
        q = P[w]; r2 = sim33.run(l, L+10+0*q[:, 0], L+10+q[:, 1], A2=L+q[:, 2], B2=L+q[:, 2]+q[:, 3], L=L, maxf=L+900, trace=True)
        X = np.array([t[0] for t in r2['tr']]); Y = np.array([t[1] for t in r2['tr']])
        for j in range(len(q)):
            n = r2['fr'][j] - L
            XS.append(X[:n, j]); YS.append(Y[:n, j]); FS.append(np.arange(L, L+n)); IDs.append(np.full(n, k)); k += 1
            rows.append((L, q[j, 1], q[j, 2], q[j, 3], r2['used'][j]))
    return np.array(rows), np.concatenate(XS), np.concatenate(YS), np.concatenate(FS), np.concatenate(IDs), tot
if __name__ == '__main__':
    t0 = time.time(); l = T.lay(**BASE)
    rows, X, Y, F, I, tot = collect(l)
    np.savez('_t132b_full.npz', rows=rows, X=X, Y=Y, F=F, I=I)
    print('runs', tot, 'wins', len(rows), 'points', len(X), 'empty', int((rows[:, 4] > 0.995).sum()), 'okL', len(set(rows[:, 0])), 'of', len(range(0, 3120, 13)), time.time()-t0)
