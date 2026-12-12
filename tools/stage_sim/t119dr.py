# T119d 빙결 포대 자리 찾기(sim30): 배치(빙결 포대 포함)를 받아 빙결 포대만 바꿔 가며 훑는다. 빙결이 WIN을 깎는 정도(판단 ② 탄 피함)를 본다.
#  사용: python t119dr.py <배치 json 파일> <KEY> <seed> <초>   → 줄마다 점수·지표·빙결 포대 json
#  조건: 빙결 켬 WIN / 끔 WIN ≤ RMAX, 출발 창 60~0.6×주기, 방치(모든 L 15f 간격) 실패, 꾹(A 0)·톡 WIN 0, 폭 NWID, 포대가 천체·우주선·Goal에서 떨어짐.
import os, sys, json, time, numpy as np
import sim30 as S
from t111g import circ, bands
PER = 360; STEPL = int(os.environ.get('STEPL', 15)); Ls = np.arange(0, PER, STEPL)
As = np.arange(0, int(os.environ.get('AMAX', 140)) + 1, 4); NST = 1
RMAX = float(os.environ.get('RMAX', 0.75)); NWID = float(os.environ.get('NWID', 5)); MAXF = int(os.environ.get('MAXF', 1200))
FPS = [int(x) for x in os.environ.get('FP', '180,240,360').split(',')]
D = json.load(open(sys.argv[1], encoding='utf-8')); lay0 = D[sys.argv[2]]
nf = int(round(lay0['fuel']*60)); Ns = np.unique(np.r_[0, 2, np.arange(0, nf + 1, NST), nf])
AA, NN = np.meshgrid(As, Ns, indexing='ij'); AA = AA.ravel(); NN = NN.ravel(); sh = (len(Ls), len(As), len(Ns))


def table(lay, **kw):
    W = np.zeros((len(Ls), len(AA)), bool); Z = np.zeros_like(W)
    for i, L in enumerate(Ls):
        o = S.run(lay, AA + L, AA + NN + L, L=int(L), maxf=int(L) + MAXF, **kw)
        W[i] = o['res'] == 1; Z[i] = o['frz_n'] > 0
    return W.reshape(sh), Z.reshape(sh)


def runlen(W):
    X = W.reshape(-1, W.shape[-1]).astype(np.int8); X = X[X.any(1)]
    if not len(X): return 0.0
    d = np.diff(np.pad(X, ((0, 0), (1, 1))), axis=1)
    return float(X.sum()/max((d == 1).sum(), 1))


def nofrz(l): return dict(l, turret=[t for t in l['turret'] if t['kind'] != 'freeze'])


if __name__ == '__main__':
    rng = np.random.default_rng(int(sys.argv[3])); secs = float(sys.argv[4]); t0 = time.time()
    base = nofrz(lay0); W0, _ = table(base); n0 = int(W0.sum())
    print('no-freeze WIN', n0, 'window', circ(W0.any((1, 2)))*STEPL, flush=True)
    # WIN 궤적 표본에서 길 점을 뽑음
    wi = np.argwhere(W0); paths = []
    for k in rng.choice(len(wi), min(12, len(wi)), replace=False):
        i, ia, inn = wi[k]; L = int(Ls[i]); a = int(As[ia]); n = int(Ns[inn])
        o = S.run(base, [L + a], [L + a + n], L=L, maxf=L + MAXF, trace=True)
        P = np.array(o['tr'])[:, :2, 0]; e = int(o['fr'][0]) - L - 1; paths.append(P[:max(e, 3)])
    pls = [(p['p'], S.PLANET[p['cls']][0]) for p in lay0['planets']] + [(b, 24) for b in lay0.get('bh', [])]
    best = []
    while time.time() - t0 < secs:
        P = paths[rng.integers(len(paths))]; j = int(rng.integers(2, len(P) - 2))
        q = P[j]; tv = P[j + 1] - P[j - 1]; tv = tv/(np.hypot(*tv) + 1e-9); nv = np.array([-tv[1], tv[0]])
        if rng.random() < 0.5: ang = np.arctan2(-tv[1], -tv[0]) + rng.choice([-1, 1])*rng.uniform(0.1, 0.5)
        else: ang = np.arctan2(nv[1], nv[0])*1 + (np.pi if rng.random() < 0.5 else 0) + rng.uniform(-0.5, 0.5)
        sd = np.array([np.cos(ang), np.sin(ang)]); fd = float(rng.uniform(80, 260)); fp = q - sd*fd
        if not (40 < fp[0] < 1110 and 40 < fp[1] < 608): continue
        if any(np.hypot(*(fp - np.asarray(c))) < r + 60 for c, r in pls) or np.hypot(*(fp - np.asarray(lay0['ship']))) < 70: continue
        if np.hypot(*(fp - np.asarray(lay0['G']))) < 70 or any(np.hypot(*(fp - np.asarray(t['p']))) < 50 for t in base['turret']): continue
        per = int(rng.choice(FPS))
        tu = dict(p=[round(fp[0]), round(fp[1])], kind='freeze', aim=round(float(np.degrees(ang)), 1), reach=round(fd + float(rng.uniform(40, 160)), 1),
                  period=per, phase=round(float(rng.integers(0, per))/60, 4))
        lay = dict(base, turret=base['turret'] + [tu])
        W, Z = table(lay); n = int(W.sum())
        if n == 0: continue
        Wo, _ = table(dict(base, turret=base['turret'] + [dict(tu, item='ability_off')])); n0 = max(int(Wo.sum()), 1)  # 몸체는 그대로, 쏘지만 않음
        if n/n0 > RMAX: continue
        cL = W.sum((1, 2)); w0 = circ(cL >= 0.3*cL.max())*STEPL
        if w0 < 60 or circ(W.any((1, 2)))*STEPL > 0.6*PER or W[:, :, :3].any() or W[:, 0, -1].any(): continue
        wid = runlen(W)
        if wid < NWID: continue
        if any(int(S.run(lay, [0], [0], L=L, maxf=L + 1800)['res'][0]) in (0, 1) for L in range(0, PER, 15)): continue
        Wa, _ = table(lay, ally=True)
        print('OK', round(n/n0, 2), 'WIN', n, 'off', n0, 'win', w0, 'wid', round(wid, 2), 'frzWIN', int((W & Z).sum()), 'ally', int(Wa.sum()),
              'A', bands(As[W.any((0, 2))], 4), 'N', bands(Ns[W.any((0, 1))], NST), json.dumps(tu), flush=True)
    print('time', round(time.time() - t0, 1))
