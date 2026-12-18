# T137h 방 탐색(t128broom 틀, sim35, 달 둘): 진입 고정 + 정지 행성 + 달 둘(주기 240f · 120f). 진입 frame E × 밀기 길이 N(0~NF) → 칸.
#  본 맵 1이 탱크 0.53초 중 20~34f를 쓰므로 방 밀기는 짧다(NF 기본 12). 좋은 방 = 답 칸이 E 창(25~65%)에서만 닿고 창 안 E마다 N 띠,
#  방치(N 0) 답 없음, 창 밖 E에서 같은 N이 틀린 칸 둘로 감. python t137h_room.py <seed> <secs>
import os
os.environ.setdefault('PER', '240'); os.environ.setdefault('NF', '12')
import sys, time, json, numpy as np, sim35
import t128b, t128broom as B
t128b.sim33 = sim35
PER = B.PER; NF = B.NF


def room_lay(cfg, E0=0):
    return dict(ship=cfg['entry'], v0=cfg['vel'], wb=(0, 0, 1152, 648), fuel=NF/60, planets=[dict(p=cfg['pc'], cls=cfg['pcls'])],
                moons=[dict(c=cfg['pc'], cls=m['cls'], R=m['R'], w=m['w'], ph=m['ph']) for m in cfg['moons']])
B.room_lay = room_lay


def rand_cfg(rng):
    entry = (float(rng.uniform(90, 200)), float(rng.uniform(170, 480)))
    sp = rng.uniform(110, 170); an = np.radians(rng.uniform(-35, 35))
    pc = (float(rng.uniform(420, 740)), float(rng.uniform(220, 430)))
    R1 = float(rng.uniform(90, 125)); R2 = float(R1 + rng.uniform(45, 80)); sg = float(rng.choice([-1, 1]))
    moons = [dict(cls=int(rng.choice([0, 1])), R=R1, w=sg*2*np.pi/2.0, ph=float(rng.uniform(0, 2*np.pi))),
             dict(cls=int(rng.choice([1, 2])), R=R2, w=float(rng.choice([-1, 1]))*2*np.pi/4.0, ph=float(rng.uniform(0, 2*np.pi)))]
    cfg = dict(entry=entry, vel=(float(sp*np.cos(an)), float(sp*np.sin(an))), pc=pc, pcls=int(rng.choice([0, 1])), moons=moons, R=R2)
    return cfg


if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2])
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0; out = []
    while time.time() - t0 < secs:
        cfg = rand_cfg(rng); H = B.table(cfg, Ns=np.arange(1, NF + 1)); k += 1
        b = B.score(cfg, H)
        if b and b[0] > 0.3:
            d = dict(cfg=cfg, ans=b[1], w1=b[2], w2=b[3], frac=b[4], nw=b[5], s=b[0]); print('HIT %.2f' % b[0], json.dumps(d), flush=True); out.append(d)
            out.sort(key=lambda o: -o['s']); json.dump(out[:20], open(f't137h_room_{seed}.json', 'w'))
    print('tried', k)
