# T128d 방 탐색(t128broom 표 재사용, env PER=300 NF=45): 답 칸은 밀기 길이 ≥ LO(캡슐 없이 남는 연료보다 김)에서만 닿고,
# 같은 E에서 짧은 밀기는 틀린 칸으로. 사용: PER=300 NF=45 LO=33 python t128droom.py <seed> <초>
import os, sys, time, json, numpy as np
import t128broom as R
from t127a import NX, NY
X, Y = R.X, R.Y; LO = int(os.environ.get('LO', 33))


def score(cfg, H):
    pc = cfg['pc']; e = cfg['entry']
    ok = (X > 70) & (X < 1080) & (Y > 90) & (Y < 580) & (np.hypot(X-pc[0], Y-pc[1]) > 110) & (np.hypot(X-e[0], Y-e[1]) > 160)
    ok &= np.abs(np.hypot(X-pc[0], Y-pc[1]) - cfg['R']) > 40
    idle = H[:, 0].any(0); Hn = H[:, 1:]
    short = Hn[:, :LO-1].any(1).any(0)          # 짧은 밀기로 닿는 칸은 답 못 됨
    longr = Hn[:, LO-1:].any(1)                 # [nE, NX, NY]
    frac = longr.mean(0)
    cand = ok & ~idle & ~short & (frac >= 0.3) & (frac <= 0.8)
    best = None
    for a in zip(*np.where(cand)):
        rE = longr[:, a[0], a[1]]
        if np.sum(rE != np.roll(rE, 1)) != 2: continue
        wid = Hn[rE][:, :, a[0], a[1]].sum(1)
        if wid.min() < 4: continue
        Hf = Hn.reshape(-1, NX, NY); Ha = Hf[:, a[0], a[1]]; ov = Hf[Ha].any(0)
        sh = Hn[rE][:, :LO-1].reshape(-1, NX, NY).mean(0)   # 창 안 짧은 밀기가 닿는 칸(틀린 포인트 후보)
        far = ok & ~ov & (np.hypot(X-X[a], Y-Y[a]) > 170)
        hc = np.where(far, sh, 0); i1 = np.unravel_index(np.argmax(hc), hc.shape)
        ov1 = Hf[Hf[:, i1[0], i1[1]]].any(0)
        hc2 = np.where(far & ~ov1 & (np.hypot(X-X[i1], Y-Y[i1]) > 170), Hf.mean(0), 0); i2 = np.unravel_index(np.argmax(hc2), hc2.shape)
        if hc[i1] <= 0 or hc2[i2] <= 0: continue
        s = min(hc[i1], hc2[i2]) * wid.mean()
        if best is None or s > best[0]:
            best = (float(s), (float(X[a]), float(Y[a])), (float(X[i1]), float(Y[i1])), (float(X[i2]), float(Y[i2])), float(frac[a]), float(wid.mean()))
    return best


if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2])
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        cfg = R.rand_cfg(rng); H = R.table(cfg); k += 1
        b = score(cfg, H)
        if b and b[0] > 0.3:
            print('HIT %.2f' % b[0], json.dumps(dict(cfg=cfg, ans=b[1], w1=b[2], w2=b[3], frac=b[4], nw=b[5])), flush=True)
    print('tried', k)
