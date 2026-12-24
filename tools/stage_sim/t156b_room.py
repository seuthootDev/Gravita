# T156b 방 탐색(t152d_room 틀, sim42): 행성 M + 달 하나(주기 240f). 본 맵 1 코어에 남는 연료 0~46f(가운데 20) → 방 밀기 N 1..46, vmax 542.
# 답 칸 = 들어가는 때 E의 25~70%에서 닿고 N 폭 ≥ 4.5, 짧은 밀기(N ≤ N0)·방치로는 안 닿음. python t156b_room.py <seed> <secs> [N0]
import os, sys, time, json, numpy as np
import t147i_room as R, sim42, t128b
t128b.sim33 = sim42; R.NF = 46; R.t128b.sim33 = sim42
def rand_cfg(r):
    e = (float(r.uniform(90, 200)), float(r.uniform(170, 480))); sp = float(r.uniform(100, 200)); a = float(r.uniform(-.7, .7))
    pc = (float(r.uniform(420, 740)), float(r.uniform(220, 430))); Rm = float(r.uniform(105, 175))
    return dict(entry=e, vel=(sp*np.cos(a), sp*np.sin(a)), pc=pc, pcls=1, moons=[dict(cls=int(r.integers(0, 3)), R=Rm, w=float(r.choice([-1, 1]))*2*np.pi/4.0, ph=float(r.uniform(0, 2*np.pi)))], R=Rm)
def table(cfg, Es=R.B.ES):
    lay = R.Q.room_lay(cfg); lay['vmax'] = 542.0; Ns = np.arange(1, R.NF + 1)
    return np.stack([t128b.cells(lay, R.RA + 0*Ns, Ns, L=int(E), maxf=int(E) + 700)[0] for E in Es])
if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); N0 = int(sys.argv[3]) if len(sys.argv) > 3 else 4; r = np.random.default_rng(seed); t0 = time.time(); k = 0; out = []
    while time.time() - t0 < secs:
        cfg = rand_cfg(r); b = R.score(cfg, table(cfg), N0); k += 1
        if b: out.append(dict(cfg=cfg, ans=b[1], w1=b[2], w2=b[3], frac=b[4], nw=b[5], s=b[0]))
    out.sort(key=lambda o: -o['s']); json.dump(out[:16], open(f't156b_room_{seed}.json', 'w')); print('tried', k, 'hits', len(out), R.FAIL); [print(round(o['s'], 2), round(o['frac'], 2), round(o['nw'], 1), o['ans'], o['w1'], o['w2']) for o in out[:6]]
