# T128b 방 탐색(sim33, t128aroom 복사): 진입 고정 + 정지 행성 + 달(주기 PER = 중력건 300). 진입 frame E(달 위상) × 밀기 길이 N → 칸.
# 좋은 방 = 답 칸이 E 창(25~65%)에서만 닿고 창 안 E마다 N 띠, 방치(N 0) 답 없음, 창 밖 E에서 같은 N이 틀린 칸 둘로 감.
# 사용: python t128aroom.py <seed> <초>
import sys, time, json, numpy as np
import sim33, t127a, t128b
from t127a import C, NX, NY
t127a.sim32 = sim33
import os
PER = int(os.environ.get("PER", 300)); ES = np.arange(0, PER, 6); NF = int(os.environ.get("NF", 54))
X, Y = np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NY)+.5)*C, indexing='ij')


def room_lay(cfg, E0=0):
    return dict(ship=cfg['entry'], v0=cfg['vel'], wb=(0, 0, 1152, 648), fuel=NF/60,
                planets=[dict(p=cfg['pc'], cls=cfg['pcls'])],
                moons=[dict(c=cfg['pc'], cls=cfg['mcls'], R=cfg['R'], w=cfg['w'], ph=cfg['ph'])])


def table(cfg, Es=ES, Ns=np.arange(1, NF+1)):
    lay = room_lay(cfg); H = []
    for E in Es:
        d, o = t128b.cells(lay, np.zeros(len(Ns), int), Ns, L=int(E), maxf=int(E)+700)
        H.append(d)
    return np.stack(H)   # [nE, 1+nN, NX, NY]  (0 = 방치)


def score(cfg, H):
    pc = cfg['pc']; e = cfg['entry']
    ok = (X > 70) & (X < 1080) & (Y > 90) & (Y < 580) & (np.hypot(X-pc[0], Y-pc[1]) > 110) & (np.hypot(X-e[0], Y-e[1]) > 160)
    ok &= np.abs(np.hypot(X-pc[0], Y-pc[1]) - cfg['R']) > 40
    idle = H[:, 0].any(0)
    reachE = H[:, 1:].any(1)                     # [nE, NX, NY]
    frac = reachE.mean(0)
    cand = ok & ~idle & (frac >= 0.25) & (frac <= 0.65)
    best = None
    for a in zip(*np.where(cand)):
        rE = reachE[:, a[0], a[1]]
        # 창이 (원형으로) 한 덩어리
        if np.sum(rE != np.roll(rE, 1)) != 2: continue
        Nb = H[:, 1:, a[0], a[1]]                  # [nE, nN]
        widths = Nb.sum(1)[rE]
        if widths.min() < 5: continue
        # 창 밖 E에서 답의 N 띠로 민 칸 → 틀린 후보
        nb = Nb[rE].any(0)
        out = H[~rE][:, 1:][:, nb]                 # [nEout, nNb, NX, NY]
        hitc = out.reshape(-1, NX, NY).mean(0)
        Hf = H[:, 1:].reshape(-1, NX, NY); Ha = Hf[:, a[0], a[1]]
        ov = Hf[Ha].any(0)                         # 답에 닿는 run이 지난 칸 = 틀린 포인트 못 둠(먼저 닿음)
        far = ok & ~ov & (np.hypot(X-X[a], Y-Y[a]) > 170) & (reachE.any(0))
        hc = np.where(far, hitc, 0)
        i1 = np.unravel_index(np.argmax(hc), hc.shape)
        ov1 = Hf[Hf[:, i1[0], i1[1]]].any(0)
        hc2 = np.where(far & ~ov1 & (np.hypot(X-X[i1], Y-Y[i1]) > 170), hitc, 0)
        i2 = np.unravel_index(np.argmax(hc2), hc2.shape)
        if hc[i1] <= 0 or hc2[i2] <= 0: continue
        s = min(hc[i1], hc2[i2]) * widths.mean()
        if best is None or s > best[0]:
            best = (float(s), (float(X[a]), float(Y[a])), (float(X[i1]), float(Y[i1])), (float(X[i2]), float(Y[i2])), float(frac[a]), float(widths.mean()))
    return best


def rand_cfg(rng):
    entry = (float(rng.uniform(90, 200)), float(rng.uniform(170, 480)))
    sp = rng.uniform(110, 170); an = np.radians(rng.uniform(-35, 35))
    pc = (float(rng.uniform(400, 760)), float(rng.uniform(190, 460)))
    pcls = int(rng.choice([0, 1])); mcls = int(rng.choice([0, 1, 2]))
    R = float(rng.uniform(95, 170)); w = float(rng.choice([-1, 1])*2*np.pi/(PER/60))
    return dict(entry=entry, vel=(float(sp*np.cos(an)), float(sp*np.sin(an))), pc=pc, pcls=pcls, mcls=mcls, R=R, w=w, ph=0.0)


if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2])
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        cfg = rand_cfg(rng); H = table(cfg); k += 1
        b = score(cfg, H)
        if b and b[0] > 0.5:
            print('HIT %.2f' % b[0], json.dumps(dict(cfg=cfg, ans=b[1], w1=b[2], w2=b[3], frac=b[4], nw=b[5])), flush=True)
    print('tried', k)


RP = (4000.0, 0.0)
def gl(p): return (RP[0] + p[0], RP[1] + p[1])


def pt_lay(cfg, pts, hole=(100.0, 100.0), fuel=None):
    """본 맵 1을 건너뛴 방 배치: 우주선이 주황 블랙홀 위에서 시작 → 출발 frame에 바로 방(진입 frame = L)."""
    return dict(ship=hole, v0=(1.0, 0.0), wb=(0, 0, 1152, 648), fuel=fuel or NF/60,
                moons=[dict(c=gl(cfg['pc']), cls=cfg['mcls'], R=cfg['R'], w=cfg['w'], ph=cfg['ph'])],
                planets=[dict(p=gl(cfg['pc']), cls=cfg['pcls'])],
                tess=dict(hole=[hole], room=dict(p=RP, size=(1152, 648), entry=cfg['entry'], vel=cfg['vel']), points=[gl(p) for p in pts]))


def pt_table(cfg, pts, Es=np.arange(0, PER, 3), Ns=np.arange(0, NF+1)):
    """[nE, nN] 포인트 번호(-1 = 실패/없음)와 core frame 확인."""
    lay = pt_lay(cfg, pts); T = np.full((len(Es), len(Ns)), -1)
    for i, E in enumerate(Es):
        o = sim33.run(lay, E + 1 + np.zeros(len(Ns), int), E + 1 + Ns, L=int(E), maxf=int(E) + 800)
        assert (o['core_f'] == E).all() or i == 0 and print('core_f', o['core_f'][:3], E)
        T[i] = np.where(o['res'] == 16, o['pt'], -1)
    return T


def show(T, Es=np.arange(0, PER, 3)):
    sym = {-1: '.', 0: 'o', 1: '^', 2: 'D'}
    for i in range(0, len(Es), 2):
        print('E%3d' % Es[i], ''.join(sym[int(v)] for v in T[i]))
