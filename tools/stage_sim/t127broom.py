# T127b 방 탐색: 진입 + 행성 하나, 밀기 **시작** A(진입 frame부터)로 포인트 셋(일찍·중간·늦게) 고르기. 길이 N은 거의 무관해야 함.
# 사용: python t127broom.py <seed> <초> [TF]   — 방치(밀기 없음) 실패, 칸마다 "A 띠"(그 A에서 N 대부분이 닿음)가 한 덩어리.
import sys, time, json, numpy as np
import sim32
from t127room import CX, CY
AS = np.arange(0, 181, 4); NMIN = 1


def sets(entry, vel, pm, cls, TF, maxf=900):
    Ns = np.arange(NMIN, TF+1, 2)
    AA = np.r_[0, np.repeat(AS, len(Ns))]; NN = np.r_[0, np.tile(Ns, len(AS))]
    lay = dict(ship=entry, v0=vel, wb=(0, 0, 1152, 648), fuel=TF/60, planets=[dict(p=pm, cls=cls)])
    o = sim32.run(lay, AA, AA+NN, L=0, maxf=maxf, trace=True)
    tr = o['tr']; xs = np.array([t[0] for t in tr]); ys = np.array([t[1] for t in tr])
    T = len(tr); lim = np.minimum(o['fr'], T); n = len(AA)
    ok = (np.arange(T)[:, None] < lim[None, :]) & (xs >= 0) & (xs < 1152) & (ys >= 0) & (ys < 640)
    gx = np.clip((xs // 16).astype(int), 0, 71); gy = np.clip((ys // 16).astype(int), 0, 39)
    m = np.zeros((n, 72, 40), bool)
    e = np.broadcast_to(np.arange(n)[None, :], xs.shape)
    m[e[ok], gx[ok], gy[ok]] = True
    d = np.zeros_like(m)
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if dx*dx + dy*dy > 6: continue
            d[:, max(dx, 0):72+min(dx, 0), max(dy, 0):40+min(dy, 0)] |= m[:, max(-dx, 0):72+min(-dx, 0), max(-dy, 0):40+min(-dy, 0)]
    hit = d.reshape(n, -1)
    idle = hit[0]; frac = hit[1:].reshape(len(AS), len(Ns), -1).mean(1)   # [A, cell]
    return o, idle, frac


def bands(idle, frac):
    out = {}
    for c in np.where(frac.max(0) >= 0.7)[0]:
        if idle[c]: continue
        on = frac[:, c] >= 0.7; off = frac[:, c] <= 0.1
        ia = np.where(on)[0]
        lo, hi = ia.min(), ia.max()
        if not on[lo:hi+1].all() or hi - lo < 2: continue
        if not (off[:lo].all() and off[hi+1:].all()):
            if (~off[:lo]).sum() + (~off[hi+1:]).sum() > 2: continue
        out[c] = (int(AS[lo]), int(AS[hi]))
    return out


def pick(b, pm, entry):
    ok = {c: r for c, r in b.items() if 90 <= CY[c] <= 580 and 70 <= CX[c] <= 1080
          and np.hypot(CX[c]-pm[0], CY[c]-pm[1]) > 110 and np.hypot(CX[c]-entry[0], CY[c]-entry[1]) > 160}
    best = None; items = sorted(ok.items(), key=lambda kv: kv[1])
    for c1, (a1, b1) in items:
        if a1 > 8: break
        for c2, (a2, b2) in items:
            if a2 < b1 + 8 or b2 - a2 < 12: continue
            if np.hypot(CX[c1]-CX[c2], CY[c1]-CY[c2]) < 170: continue
            for c3, (a3, b3) in items:
                if a3 < b2 + 8: continue
                if min(np.hypot(CX[c3]-CX[c], CY[c3]-CY[c]) for c in (c1, c2)) < 170: continue
                s = min(b1-a1, b2-a2, b3-a3)
                if best is None or s > best[0]: best = (s, [(c1, a1, b1), (c2, a2, b2), (c3, a3, b3)])
    return best


if __name__ == '__main__':
    seed, secs = int(sys.argv[1]), float(sys.argv[2]); TF = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    rng = np.random.default_rng(seed); t0 = time.time(); k = 0
    while time.time() - t0 < secs:
        entry = (float(rng.uniform(90, 250)), float(rng.uniform(150, 500)))
        sp = rng.uniform(90, 170); an = np.radians(rng.uniform(-40, 40)); vel = (float(sp*np.cos(an)), float(sp*np.sin(an)))
        pm = (float(rng.uniform(380, 850)), float(rng.uniform(150, 500))); cls = int(rng.integers(0, 3))
        o, idle, frac = sets(entry, vel, pm, cls, TF); k += 1
        if o['res'][0] not in (2, 4): continue
        r = pick(bands(idle, frac), pm, entry)
        if r and r[0] >= 12:
            pts = [(float(CX[c]), float(CY[c]), int(a), int(b)) for c, a, b in r[1]]
            print('HIT', r[0], json.dumps(dict(entry=entry, vel=vel, pm=pm, cls=cls, idle=int(o['res'][0]), pts=pts)), flush=True)
    print('tried', k)
