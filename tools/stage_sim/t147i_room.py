# T147i 방 탐색(t137h_room 틀, sim40): 행성 L + 달 둘(주기 120f·240f). 급유가 꼭 필요하게 답은 밀기 N0+1f 이상에서만(요정 급유 없이 코어에 온 탱크는 12f 이하).
# 방 밀기 시작 = 진입 + RA. 답 칸 = 들어가는 때 E의 25~70%에서 닿고 닿는 E의 가운데값 N 폭 ≥ 5, 창 밖 같은 밀기는 틀린 칸 둘로. python t147i_room.py <seed> <secs> [N0]
import os; os.environ['PER'] = '240'; os.environ['NF'] = '24'
import sys, time, json, numpy as np, sim40, t128b, t128broom as B, t137h_room as Q
t128b.sim33 = sim40; RA = 12; NF = 24; X, Y = B.X, B.Y
def rand_cfg(r):
    c = Q.rand_cfg(r); c['pcls'] = 2; R1 = float(r.uniform(112, 140)); c['moons'][0].update(cls=0, R=R1); c['moons'][1].update(cls=int(r.integers(0, 2)), R=R1 + float(r.uniform(45, 75))); c['R'] = c['moons'][1]['R']
    sp = float(r.uniform(100, 200)); a = float(r.uniform(-.7, .7)); c['vel'] = (sp*np.cos(a), sp*np.sin(a)); return c
def table(cfg, Es=B.ES):
    lay = Q.room_lay(cfg); lay['vmax'] = 368.0; Ns = np.arange(1, NF + 1); return np.stack([t128b.cells(lay, RA + 0*Ns, Ns, L=int(E), maxf=int(E) + 700)[0] for E in Es])
FAIL = {}
def score(cfg, H, N0):
    pc = cfg['pc']; e = cfg['entry']; d = np.hypot(X-pc[0], Y-pc[1]); ok = (X > 70) & (X < 1080) & (Y > 90) & (Y < 580) & (np.hypot(X-e[0], Y-e[1]) > 180) & (d > 120)
    for m in cfg['moons']: ok &= np.abs(d - m['R']) > 42
    lo = H[:, :N0+1].any((0, 1)); G = H[:, N0+1:]; rE = G.any(1); fr = rE.mean(0); wd = np.where(rE, G.sum(1), 0).sum(0)/np.maximum(rE.sum(0), 1)
    c = ok & ~lo; c1 = c & (fr >= .25) & (fr <= .7) & (wd >= 4.5); FAIL['cells'] = FAIL.get('cells', 0) + int(c.any()); FAIL['win'] = FAIL.get('win', 0) + int(c1.any())
    if not c1.any(): return None
    best = None; Hf = H.reshape(-1, *X.shape)
    for a in list(zip(*np.where(c1)))[:40]:
        ov = Hf[Hf[:, a[0], a[1]]].any(0); out = G[~rE[:, a[0], a[1]]].reshape(-1, *X.shape).mean(0) + .3*H[:, 1:N0+1].reshape(-1, *X.shape).mean(0)
        h1 = np.where(ok & ~ov & (np.hypot(X-X[a], Y-Y[a]) > 150), out, 0); i1 = np.unravel_index(np.argmax(h1), h1.shape); h2 = np.where(np.hypot(X-X[i1], Y-Y[i1]) > 150, h1, 0); i2 = np.unravel_index(np.argmax(h2), h2.shape)
        if h1[i1] < .04 or h2[i2] < .04: FAIL['wrong'] = FAIL.get('wrong', 0) + 1; continue
        s = min(h1[i1], h2[i2])*wd[a]*min(1, fr[a]/.35)
        if best is None or s > best[0]: best = (float(s), (float(X[a]), float(Y[a])), (float(X[i1]), float(Y[i1])), (float(X[i2]), float(Y[i2])), float(fr[a]), float(wd[a]))
    return best
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); N0 = int(sys.argv[3]) if len(sys.argv) > 3 else 12; r = np.random.default_rng(seed); t0 = time.time(); k = 0; out = []
    while time.time() - t0 < secs:
        cfg = rand_cfg(r); b = score(cfg, table(cfg), N0); k += 1
        if b: out.append(dict(cfg=cfg, ans=b[1], w1=b[2], w2=b[3], frac=b[4], nw=b[5], s=b[0]))
    out.sort(key=lambda o: -o['s']); json.dump(out[:16], open(f't147i_room_{seed}.json', 'w')); print('tried', k, 'hits', len(out), FAIL); [print(round(o['s'], 2), round(o['frac'], 2), round(o['nw'], 1), o['ans'], o['w1'], o['w2']) for o in out[:6]]
