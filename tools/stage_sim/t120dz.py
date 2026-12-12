# T120d 빙결 포대 자리 찾기(sim31, t119dz 틀, 주기 300): 빙결탄이 출발 창 **가운데**에서 일부 (L, A)만 잡아(피할 수 있음 = 판단 ② 탄 피함) WIN을 깎는 자리를 찾는다.
#  사용: python t120dz.py <배치 json> <KEY> <seed> <초>  (KEY 배치의 빙결 포대는 버리고 새로 놓음)
#  지표: lost = 빙결 무효(몸체 그대로)일 때 WIN인데 켜면 진 (L,A,N) 수, dodge = 진 것이 있으면서 같은 L에 WIN이 남은 L 수, 창 = WIN이 최대의 30% 이상인 L 연속 길이.
import os, sys, json, time, numpy as np
import sim31 as S
from t111g import circ, bands
L0, L1, LS = [int(x) for x in os.environ.get('LR', '0,300,10').split(',')]; Ls = np.arange(L0, L1, LS)
As = np.arange(0, int(os.environ.get('AMAX', 80)) + 1, 2); MAXF = int(os.environ.get('MAXF', 1200))
FPS = [int(x) for x in os.environ.get('FP', '150,300').split(',')]; LOSTR = float(os.environ.get('LOSTR', 0.1)); MIND = int(os.environ.get('MIND', 3))
D = json.load(open(sys.argv[1], encoding='utf-8')); lay0 = D[sys.argv[2]]
base = dict(lay0, turret=[t for t in lay0['turret'] if t['kind'] != 'freeze'])
nf = int(round(lay0['fuel']*60)); Ns = np.arange(0, nf + 1)
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); sh = (len(Ls), len(As), len(Ns))


def table(lay, **kw):
    W = np.zeros((len(Ls), len(AA)), bool)
    for i, L in enumerate(Ls):
        W[i] = S.run(lay, AA + L, AA + NN + L, L=int(L), maxf=int(L) + MAXF, **kw)['res'] == 1
    return W.reshape(sh)


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[3])); secs = float(sys.argv[4]); t0 = time.time()
    W0 = table(base); c0 = W0.sum((1, 2)); print('no turret WIN', int(W0.sum()), 'per L', c0.tolist(), flush=True)
    good = np.argwhere(W0[:, :, :].any(2)); paths = []
    for k in rng.choice(len(good), min(16, len(good)), replace=False):
        i, ia = good[k]; L = int(Ls[i]); a = int(As[ia]); n = int(Ns[W0[i, ia]].mean())
        o = S.run(base, [L + a], [L + a + n], L=L, maxf=L + MAXF, trace=True)
        P = np.array(o['tr'])[:, :2, 0]; e = int(o['fr'][0]) - L - 1; paths.append(P[:max(e, 3)])
    pls = [(p['p'], S.PLANET[p['cls']][0]) for p in lay0['planets']] + [(b, 24) for b in lay0.get('bh', [])]
    while time.time() - t0 < secs:
        P = paths[rng.integers(len(paths))]; j = int(rng.integers(2, min(len(P) - 2, 200)))
        q = P[j]; tv = P[j + 1] - P[j - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
        ang = np.arctan2(nv[1], nv[0]) + (np.pi if rng.random() < 0.5 else 0) + rng.uniform(-0.6, 0.6)
        sd = np.array([np.cos(ang), np.sin(ang)]); fd = float(rng.uniform(80, 260)); fp = q - sd*fd
        if not (40 < fp[0] < 1110 and 40 < fp[1] < 608): continue
        if any(np.hypot(*(fp - np.asarray(c))) < r + 60 for c, r in pls) or np.hypot(*(fp - np.asarray(lay0['ship']))) < 70: continue
        if np.hypot(*(fp - np.asarray(lay0['G']))) < 70 or any(np.hypot(*(fp - np.asarray(t['p']))) < 50 for t in base['turret']): continue
        per = int(rng.choice(FPS))
        tu = dict(p=[round(fp[0]), round(fp[1])], kind='freeze', aim=round(float(np.degrees(ang)), 1), reach=round(fd + float(rng.uniform(40, 160)), 1),
                  period=per, phase=round(float(rng.integers(0, per))/60, 4))
        lay = dict(base, turret=base['turret'] + [tu]); W = table(lay)
        if (W == W0).all(): continue
        Wo = table(dict(base, turret=base['turret'] + [dict(tu, item='ability_off')]))
        lost = Wo & ~W; n = int(W.sum()); no = int(Wo.sum())
        if os.environ.get('DEB'): print(' c lost', int(lost.sum()), 'of', no, 'lostL', int(lost.any((1, 2)).sum()), 'dodge', int((lost.any((1, 2)) & W.any((1, 2))).sum()), 'per', per, flush=True)
        if lost.sum() < LOSTR*no: continue
        cl = lost.any((1, 2)); kept = W.any((1, 2)); dodge = int((cl & kept).sum())
        cL = W.sum((1, 2)); w0 = circ(cL >= 0.3*cL.max())*LS
        if dodge < MIND or w0 < 60 or W[:, :, :3].any() or W[:, 0, -1].any(): continue
        if any(int(S.run(lay, [0], [0], L=L, maxf=L + 1800)['res'][0]) in (0, 1) for L in range(0, 300, 15)): continue
        Wa = table(lay, ally=True)
        print('OK lost', int(lost.sum()), round(lost.sum()/no, 2), 'WIN', n, 'off', no, 'dodgeL', dodge, 'lostL', [int(x) for x in Ls[cl]], 'win', w0,
              'ally', int(Wa.sum()), json.dumps(tu), flush=True)
    print('time', round(time.time() - t0, 1))
