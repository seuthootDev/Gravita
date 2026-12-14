# T132c L 훑기: 떠나기 조작(n0,a,n1) × 출구 뒤 밀기 (c, n2) × 출발 L — 태양 플레어·캡슐·봉인탄 박자
import numpy as np, sim33, t132c_lay as T, t132c_ch as C, time
def ctrls(l):
    lb = dict(l, fuel=5.0, sun=[dict(l['sun'][0], period=0)], turret=[])
    P, wf, _ = C.first(lb, maxf=700)
    k = np.where(wf >= 0)[0]
    return P[k], wf[k]
def sweep(l, P, wf, Ls, c=5, n2s=range(0, 49, 2), maxf=1300):
    n2s = np.array(list(n2s)); out = np.zeros((len(Ls), len(P), len(n2s)), bool); cap = np.zeros_like(out); seal = np.zeros_like(out)
    Q = np.array([(j, n2) for j in range(len(P)) for n2 in n2s]); p = P[Q[:, 0]]; w = wf[Q[:, 0]]
    for li, L in enumerate(Ls):
        r = sim33.run(l, L+0*p[:, 0], L+p[:, 0], A2=L+p[:, 1], B2=L+p[:, 1]+p[:, 2], A3=L+w+c, B3=L+w+c+Q[:, 1], L=L, maxf=L+maxf)
        out[li] = ((r['res'] == 1) & (r['warped'] == 1)).reshape(len(P), len(n2s))
        cap[li] = (r['cap_n'] > 0).reshape(len(P), len(n2s)); seal[li] = (r['seal_n'] > 0).reshape(len(P), len(n2s))
    return out, cap, seal
def summary(W, Ls):
    """조작마다 이기는 L 비율·n2 띠."""
    anyw = W.any(2)            # L × 조작
    frac = anyw.mean(0)
    return frac
if __name__ == '__main__':
    import sys
    F = float(sys.argv[1]); per = int(sys.argv[2]) if len(sys.argv) > 2 else 900
    T.TANKER = dict(p=(1160.0, 575.0), kind='tanker', aim=16.7, reach=260.0, period=300, phase=0.0)
    if len(sys.argv) > 3: T.SEAL = dict(p=(1130.0, 566.0), kind='shell', aim=16.7, reach=290.0, period=240, phase=float(sys.argv[3]))
    l = T.lay(fuel=F)
    P, wf = ctrls(l)
    Ls = list(range(0, per, 6)); t0 = time.time()
    W, cap, seal = sweep(l, P, wf, Ls)
    Wn, _, _ = sweep(T.lay(fuel=F, tanker=None), P, wf, Ls)
    Ws, _, _ = sweep(T.lay(fuel=F, seal=None), P, wf, Ls)
    print('no seal', int(Ws.any(2).sum()), 'wins hit by seal', int((W & seal).any(2).sum()))
    print('time', round(time.time()-t0), 'ctrl', len(P), 'win (ctrl,L)', int(W.any(2).sum()), 'no tanker', int(Wn.any(2).sum()), 'wins w/o capsule', int((W & ~cap).any(2).sum()))
    fr = W.any(2).mean(0)
    print('L frac per ctrl pct', np.round(np.percentile(fr[fr > 0], [10, 50, 90]), 2) if (fr > 0).any() else None, 'ctrls winning', int((fr > 0).sum()))
