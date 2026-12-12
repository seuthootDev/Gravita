# T119a 구조 캡슐 자리 탐색(sim30): KEY 배치(캡슐 없음)의 WIN 길 한 점(절대 프레임 fa)에서 옆으로 OFF 떨어진 점을 fa에 지나
#  얼음 행성 중심 쪽으로 표류(끝 = 표면)하는 캡슐을 무작위로 두고 잰다: 구조 WIN 수 · 구조 없는 WIN 남은 비율 · N 평균(구조/아님).
#  좋음 = 구조 WIN RLO~RHI, 남은 비율 ≥ KEEP.  사용: python t119ar.py <seed> <초>
import os, sys, json, time, numpy as np
import sim30 as S
D = json.load(open(os.path.join(os.path.dirname(__file__), 't119a_c.json'), encoding='utf-8'))
lay = dict(D[os.environ.get('KEY', 's5c')], rescue=[])
nf = int(round(lay['fuel']*60)); PER = 240; Ls = np.arange(0, PER, 10)
As = np.arange(0, 121, 2); Ns = np.arange(0, nf + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel()
RLO = int(os.environ.get('RLO', 40)); RHI = int(os.environ.get('RHI', 600)); KEEP = float(os.environ.get('KEEP', 0.85))
OFF0 = float(os.environ.get('OFF0', 15)); OFF1 = float(os.environ.get('OFF1', 80))
ice = next(p for p in lay['planets'] if p.get('ab') == 'ice'); IC = np.asarray(ice['p'], float); IB = S.PLANET[ice['cls']][0]


def table(l, trace=False):
    W = np.zeros((len(Ls), len(AA)), bool); R = np.zeros_like(W); T = []
    for i, L in enumerate(Ls):
        o = S.run(l, AA + L, AA + NN + L, L=int(L), maxf=int(L) + 1200, trace=trace)
        W[i] = o['res'] == 1; R[i] = o['resc']
        if trace: T.append((np.array(o['tr'])[:, :2, :], o['fr'] - L))
    return W, R, T


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[1])); secs = float(sys.argv[2])
    W0, _, T = table(lay, trace=True); base = W0.sum(); print('base', int(base), flush=True)
    idx = np.argwhere(W0); NNg = np.tile(NN, (len(Ls), 1))
    t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        i, e = idx[int(rng.integers(len(idx)))]; P, fr = T[i]; end = int(fr[e]) - 1
        a = int(AA[e]); n_ = int(NN[e]); j = int(rng.integers(max(3, a - 40), min(a + n_, end - 3))); q = P[j, :, e]; tv = P[j + 2, :, e] - P[j - 1, :, e]; tv = tv/(np.hypot(*tv) + 1e-9)
        qc = q + np.array([-tv[1], tv[0]])*rng.choice([-1, 1])*float(rng.uniform(OFF0, OFF1))
        dv = IC - qc; dist = float(np.hypot(*dv))
        if dist < IB + 25: continue
        dv /= dist; fa = int(Ls[i]) + j; dt = S.RESCUE_SPEED*fa/60.0; cp0 = qc - dv*dt
        if not (30 < cp0[0] < 1120 and 30 < cp0[1] < 618): continue
        if any(np.hypot(*(cp0 - np.asarray(p['p']))) < S.PLANET[p['cls']][0] + 30 for p in lay['planets']): continue
        rc = dict(p=[round(float(cp0[0]), 1), round(float(cp0[1]), 1)], ang=round(float(np.degrees(np.arctan2(dv[1], dv[0]))), 1), len=round(dist + dt - IB, 1))
        W, R, _ = table(dict(lay, rescue=[rc])); k += 1
        nr = int(R.sum()); keep = (W & ~R).sum()/base
        Rr = R.reshape(len(Ls), len(As), len(Ns)); bw = float(Rr.sum(2)[Rr.any(2)].mean()) if nr else 0
        dd = []
        W0r = W0.reshape(Rr.shape)
        for (li, ai) in np.argwhere(Rr.any(2)):
            if W0r[li, ai].any(): dd.append(Ns[Rr[li, ai]].min() - Ns[W0r[li, ai]].min())
        dm = float(np.mean(dd)) if dd else 99
        if RLO <= nr <= RHI and keep >= KEEP and bw >= float(os.environ.get('BW', 2.5)) and dm >= float(os.environ.get('DM', 3)):
            print('OK resc', nr, 'bw', round(bw, 1), 'dN', round(dm, 1), 'keep', round(float(keep), 2), 'N', round(float(NNg[W & ~R].mean()), 1), round(float(NNg[R].mean()), 1),
                  'Ls', int(R.any(1).sum()), 'fa', fa, json.dumps(rc), flush=True)
    print('n', k)
