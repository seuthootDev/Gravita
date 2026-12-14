# INBOX 93 바늘: 입구 E 후보마다 전체 사슬(플레어·급유선·봉인탄 켬) — L마다 (n0,a)별 이기는 연속 n1 최장
N2RUN = 3   # n2 띠 ≥ 6f(2f 간격 3칸)
import numpy as np, sim33, t132c_lay as T, t132c_loc as Lc, sys, time
def ev(E, Ls=range(0, 300, 30), n0s=(18, 22, 26), As=range(200, 300, 3), N1=range(4, 45), N2=range(0, 61, 2), Cs=(6,), verbose=False, lay_kw={}):
    T.E = E; N1 = np.array(N1); P = np.array([(n0, a, n1) for n0 in n0s for a in As for n1 in N1])
    lb = T.lay(fuel=Lc.F, sun=dict(T.SUN, period=0), tanker=None, seal=None, **lay_kw)
    r = sim33.run(lb, 0*P[:, 0], P[:, 0], A2=P[:, 1], B2=P[:, 1]+P[:, 2], maxf=800, trace=True); tr = r['tr']
    X = np.array([t[0] for t in tr]); Y = np.array([t[1] for t in tr]); FU = np.array([t[4] for t in tr])
    fe = FU[np.clip(P[:, 1]+P[:, 2], 0, len(tr)-1), np.arange(len(P))] > 1e-6   # 떠나기 끝에 연료가 남음 = 길이가 결과를 정함(꾹 아님)
    h = np.hypot(X-T.X[0], Y-T.X[1]) < 3
    W = np.where(h.any(0), h.argmax(0), -1)
    d = np.hypot(X-T.SUN['p'][0], Y-T.SUN['p'][1])
    for i in np.where(W >= 0)[0]:
        if d[:W[i], i].min() > 150: W[i] = -1
    ok = np.where(W >= 0)[0]; l = T.lay(fuel=Lc.F, **lay_kw); best = {}
    if not len(ok): return 0, 0, {}
    Q = np.array([(i, c, n2) for i in ok for c in Cs for n2 in N2]); i = Q[:, 0]
    for L in Ls:
        rr = sim33.run(l, L+0*i, L+P[i, 0], A2=L+P[i, 1], B2=L+P[i, 1]+P[i, 2], A3=L+W[i]+Q[:, 1], B3=L+W[i]+Q[:, 1]+Q[:, 2], L=L, maxf=L+1500)
        ww = ((rr['res'] == 1) & (rr['warped'] == 1)).reshape(len(ok), len(Cs), len(N2))
        okn2 = np.zeros(len(ok), bool)
        for ci in range(len(Cs)):
            cur = np.zeros(len(ok), int); mx2 = np.zeros(len(ok), int)
            for j in range(1, len(N2)): cur = np.where(ww[:, ci, j], cur+1, 0); mx2 = np.maximum(mx2, cur)
            okn2 |= mx2 >= N2RUN
        okn2 &= ~ww[:, :, 0].any(1)   # 출구 뒤 무추진 WIN = 판단 ③ 우회
        win = np.zeros(len(P), bool); win[ok[okn2]] = True; win &= fe
        Wn = win.reshape(-1, len(N1))
        for k, row in enumerate(Wn):
            cur = mx = 0
            for v in row: cur = cur+1 if v else 0; mx = max(mx, cur)
            if mx: best[(L, k)] = mx
    runs = np.array(list(best.values())) if best else np.zeros(1)
    return int((runs >= 6).sum()), int(runs.max()), best
if __name__ == '__main__':
    t0 = time.time()
    cands = [tuple(map(float, s.split(','))) for s in sys.argv[1:]]
    for E in cands:
        n6, mx, best = ev(E); print(E, '(L,n0a) run>=6', n6, 'max', mx, 'cells', len(best), 't', round(time.time()-t0))
