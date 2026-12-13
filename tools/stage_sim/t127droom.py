# T127d 방 탐색: 진입 + 행성 둘(두 번 스윙), 밀기 길이 N(진입 프레임부터)으로 포인트 셋. t127room 틀.
# 사용: python t127droom.py <seed> <초> [탱크초]
import sys, time, json, numpy as np
import sim32
from t127room import bands, pick, CX, CY

def sets2(entry, vel, p1, p2, nf, maxf=900):
    lay = dict(ship=entry, v0=vel, wb=(0, 0, 1152, 648), fuel=nf/60, planets=[dict(p=p1[0], cls=p1[1]), dict(p=p2[0], cls=p2[1])])
    Ns = np.arange(0, nf+1)
    o = sim32.run(lay, np.zeros(len(Ns), int), Ns, L=0, maxf=maxf, trace=True)
    tr = o['tr']; xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr])
    lim = np.minimum(o['fr'], len(tr))
    hit = np.zeros((len(Ns), len(CX)), bool)
    for i in range(len(Ns)):
        x = xs[:lim[i], i][::2]; y = ys[:lim[i], i][::2]
        if len(x) == 0: continue
        d2 = (x[:, None]-CX[None, :])**2 + (y[:, None]-CY[None, :])**2
        hit[i] = (d2 < 40**2).any(0)
    # 두 번째 행성 영향권을 지난 원소만 셈(두 번 스윙)
    near2 = np.zeros(len(Ns), bool)
    for i in range(len(Ns)):
        x = xs[:lim[i], i]; y = ys[:lim[i], i]
        near2[i] = ((x-p2[0][0])**2 + (y-p2[0][1])**2 < (170 if p2[1] else 150)**2).any() and ((x-p1[0][0])**2 + (y-p1[0][1])**2 < (170 if p1[1] else 150)**2).any()
    return o, hit, near2

if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); nf = int(float(sys.argv[3])*60) if len(sys.argv) > 3 else 60
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        entry = (float(rng.uniform(90, 200)), float(rng.uniform(150, 500)))
        sp = rng.uniform(110, 170); an = np.radians(rng.uniform(-40, 40)); vel = (float(sp*np.cos(an)), float(sp*np.sin(an)))
        p1 = ((float(rng.uniform(330, 560)), float(rng.uniform(130, 520))), int(rng.choice([0, 1])))
        p2 = ((float(rng.uniform(620, 950)), float(rng.uniform(130, 520))), int(rng.choice([0, 1])))
        if np.hypot(p1[0][0]-p2[0][0], p1[0][1]-p2[0][1]) < 260: continue
        o, hit, n2 = sets2(entry, vel, p1, p2, nf); k += 1
        if o['res'][0] not in (2, 4): continue
        hit = hit & n2[:, None]
        hit[0] = False
        r = pick(bands(hit), p1[0], entry)
        if r and r[0] >= 6:
            if min(np.hypot(CX[c]-p2[0][0], CY[c]-p2[0][1]) for c, a, b in r[1]) < 100: continue
            pts = [(float(CX[c]), float(CY[c]), int(a), int(b)) for c, a, b in r[1]]
            print('HIT', r[0], json.dumps(dict(entry=entry, vel=vel, p1=p1, p2=p2, idle=int(o['res'][0]), pts=pts)), flush=True)
    print('tried', k)
