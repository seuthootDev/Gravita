# T128e Stage 90 방 탐색: t128broom(진입 E 창 × 밀기 N 표 + 점수)을 달 둘로. 달 1 주기 PER, 달 2 주기 PER/2(반대 방향 가능).
# 사용: PER=240 NF=54 python t128eroom.py <seed> <초>
import sys, time, json, numpy as np
import t128broom as R

PER = R.PER


def room_lay(cfg, E0=0):
    return dict(ship=cfg['entry'], v0=cfg['vel'], wb=(0, 0, 1152, 648), fuel=R.NF/60,
                planets=[dict(p=cfg['pc'], cls=cfg['pcls'])],
                moons=[dict(c=cfg['pc'], cls=m['cls'], R=m['R'], w=m['w'], ph=m['ph']) for m in cfg['moons']])


def rand_cfg(rng):
    c = R.rand_cfg(rng)
    R1 = float(rng.uniform(95, 140)); R2 = float(rng.uniform(R1 + 45, 200))
    w1 = float(rng.choice([-1, 1])*2*np.pi/(PER/60)); w2 = float(rng.choice([-1, 1])*2*np.pi/(PER/2/60))
    c['moons'] = [dict(cls=int(rng.choice([0, 1])), R=R1, w=w1, ph=0.0), dict(cls=int(rng.choice([0, 1, 2])), R=R2, w=w2, ph=float(rng.uniform(0, 2*np.pi)))]
    c['R'] = R2   # score: 칸이 바깥 궤도에서 40px 떨어지게
    return c


R.room_lay = room_lay

if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2])
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        cfg = rand_cfg(rng); H = R.table(cfg); k += 1
        b = R.score(cfg, H)
        if b and b[0] > 0.3:
            print('HIT %.2f' % b[0], json.dumps(dict(cfg=cfg, ans=b[1], w1=b[2], w2=b[3], frac=b[4], nw=b[5])), flush=True)
    print('tried', k)
