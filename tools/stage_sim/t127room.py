# T127a 방 탐색: 진입(자리·속도) + 행성 M 하나, 밀기 길이 N(진입 프레임부터)으로 포인트 셋(짧게·중간·길게) 고르기.
# 사용: python t127room.py <seed> <초>   — 방치(N 0) 실패(충돌·맵 밖), 세 띠 폭·틈 조건을 만족하는 배치 출력.
import sys, time, json, numpy as np
import sim32
NF = 90; G = 16
XS = np.arange(G/2, 1152, G); YS = np.arange(G/2, 648, G)
CX, CY = np.meshgrid(XS, YS, indexing='ij'); CX = CX.ravel(); CY = CY.ravel()


def sets(entry, vel, pm, cls=1, nf=NF, maxf=720):
    lay = dict(ship=entry, v0=vel, wb=(0, 0, 1152, 648), fuel=nf/60, planets=[dict(p=pm, cls=cls)])
    Ns = np.arange(0, nf+1)
    o = sim32.run(lay, np.zeros(len(Ns), int), Ns, L=0, maxf=maxf, trace=True)
    tr = o['tr']; xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr])
    lim = np.minimum(o['fr'], len(tr))
    hit = np.zeros((len(Ns), len(CX)), bool)
    for i in range(len(Ns)):
        x = xs[:lim[i], i]; y = ys[:lim[i], i]
        if len(x) == 0: continue
        x = x[::2]; y = y[::2]
        d2 = (x[:, None]-CX[None, :])**2 + (y[:, None]-CY[None, :])**2
        hit[i] = (d2 < 40**2).any(0)   # 44보다 조금 안쪽(2프레임 표본)
    return o, hit


def bands(hit):
    """칸마다 닿는 N이 한 덩어리면 (lo, hi) 아니면 None."""
    out = {}
    for c in np.where(hit[1:].any(0))[0]:
        ns = np.where(hit[1:, c])[0] + 1
        if hit[0, c]: continue
        if ns.max() - ns.min() + 1 == len(ns) and len(ns) >= 6:
            out[c] = (ns.min(), ns.max())
    return out


def pick(b, pm, entry):
    ok = {c: r for c, r in b.items() if CY[c] >= 90 and CY[c] <= 580 and 70 <= CX[c] <= 1080
          and np.hypot(CX[c]-pm[0], CY[c]-pm[1]) > 110 and np.hypot(CX[c]-entry[0], CY[c]-entry[1]) > 160}
    best = None
    items = sorted(ok.items(), key=lambda kv: kv[1])
    for c1, (a1, b1) in items:
        if a1 > 25: break
        for c2, (a2, b2) in items:
            if a2 < b1 + 3 or b2 - a2 < 7: continue
            if np.hypot(CX[c1]-CX[c2], CY[c1]-CY[c2]) < 170: continue
            for c3, (a3, b3) in items:
                if a3 < b2 + 3: continue
                if min(np.hypot(CX[c3]-CX[c], CY[c3]-CY[c]) for c in (c1, c2)) < 170: continue
                s = min(b1-a1, b2-a2, b3-a3)
                if best is None or s > best[0]: best = (s, [(c1, a1, b1), (c2, a2, b2), (c3, a3, b3)])
    return best


if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2])
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        entry = (float(rng.uniform(90, 200)), float(rng.uniform(200, 450)))
        sp = rng.uniform(110, 180); an = np.radians(rng.uniform(-35, 35)); vel = (float(sp*np.cos(an)), float(sp*np.sin(an)))
        pm = (float(rng.uniform(380, 820)), float(rng.uniform(150, 500)))
        o, hit = sets(entry, vel, pm); k += 1
        if o['res'][0] not in (2, 4): continue
        r = pick(bands(hit), pm, entry)
        if r and r[0] >= 6:
            pts = [(float(CX[c]), float(CY[c]), int(a), int(b)) for c, a, b in r[1]]
            print('HIT', r[0], json.dumps(dict(entry=entry, vel=vel, pm=pm, idle=int(o['res'][0]), pts=pts)), flush=True)
    print('tried', k)
