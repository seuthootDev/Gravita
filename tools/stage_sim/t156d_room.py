# T156d 방 탐색(t152i_room 사본, vmax 397 = 144 본 맵)(t147i_room 틀 = 행성 L + 달 둘, sim42): 본 맵 1 코어에 남는 연료 1~25f(가운데 13) → 방 밀기 N 1..25, vmax 479.
# 답 칸 = 들어가는 때 E의 25~70%에서 닿고 N 폭 ≥ 4.5, 짧은 밀기(N ≤ N0)·방치로는 안 닿음. python t152i_room.py <seed> <secs> [N0]
import os; os.environ['PER'] = '240'; os.environ['NF'] = '25'
import sys, time, json, numpy as np
import t147i_room as R, sim42, t128b
t128b.sim33 = sim42; R.NF = 25; R.t128b.sim33 = sim42
def table(cfg, Es=R.B.ES):
    lay = R.Q.room_lay(cfg); lay['vmax'] = 397.0; Ns = np.arange(1, R.NF + 1)
    return np.stack([t128b.cells(lay, R.RA + 0*Ns, Ns, L=int(E), maxf=int(E) + 700)[0] for E in Es])
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); N0 = int(sys.argv[3]) if len(sys.argv) > 3 else 4; r = np.random.default_rng(seed); t0 = time.time(); k = 0; out = []
    while time.time() - t0 < secs:
        cfg = R.rand_cfg(r); b = R.score(cfg, table(cfg), N0); k += 1
        if b: out.append(dict(cfg=cfg, ans=b[1], w1=b[2], w2=b[3], frac=b[4], nw=b[5], s=b[0]))
    out.sort(key=lambda o: -o['s']); json.dump(out[:16], open(f't156d_room_{seed}.json', 'w')); print('tried', k, 'hits', len(out), R.FAIL); [print(round(o['s'], 2), round(o['frac'], 2), round(o['nw'], 1), o['ans'], o['w1'], o['w2']) for o in out[:6]]
