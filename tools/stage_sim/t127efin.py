# T127e Stage 85 피날레(웜홀 연쇄 + 바람 띠) 확인/탐색. 입구 E에 닿는 순간 상태(속도) 표본 → 출구 X에서 입력 없이 Goal?
#  사용: python t127efin.py states | try
import sys, json, numpy as np
import sim32, t127e, t127e_lay as Y


def states(k=160, seed=0):
    F = int(round(Y.FUEL*60)); lay = Y.base(G=Y.E)
    P = np.array([(n1, d2, n2) for n1 in range(0, F+1, 2) for d2 in range(0, 91, 10) for n2 in range(1, F+1)])
    o, cf = t127e.run2(lay, P, maxf=700, trace=True); w = np.where(o['res'] == 1)[0]
    tr = o['tr']; out = []
    for i in w:
        t = tr[min(o['fr'][i]-1, len(tr)-1)]; out.append((float(t[2][i]), float(t[3][i])))
    rng = np.random.default_rng(seed); out = np.array(out)
    return out[rng.choice(len(out), min(k, len(out)), replace=False)]


def fin_lay(X, d, belt_len, acc, gap1, w1o, gap2, w2o, gl):
    """X = 출구, d = 방향(도). 띠 = X 앞 30부터 belt_len, W1 = 띠 끝 + gap1, W1 출구 w1o, W2 = w1o + d*gap2, W2 출구 w2o, Goal = w2o + d*gl."""
    a = np.radians(d); u = np.array([np.cos(a), np.sin(a)]); X = np.array(X)
    bc = X + u*(30 + belt_len/2); w1 = X + u*(30 + belt_len + gap1)
    w2 = np.array(w1o) + u*gap2; G = np.array(w2o) + u*gl
    T = lambda v: (float(v[0]), float(v[1]))
    return dict(wind=[dict(p=T(bc), size=(float(belt_len), 120.0), ang=float(d), acc=float(acc))],
                worm=[dict(p=T(w1), partner=1, off=(0.0, 0.0)), dict(p=T(w1o), partner=0, off=(0.0, 0.0)),
                      dict(p=T(w2), partner=3, off=(0.0, 0.0)), dict(p=T(w2o), partner=2, off=(0.0, 0.0))],
                G=T(G), fin=dict(p=T(X), r=60.0, vmax=900.0))


def check(fl, X, S, maxf=600):
    ok = 0; res = []
    for vx, vy in S:
        lay = dict(ship=(X[0], X[1]), v0=(vx, vy), wb=Y.WB, fuel=Y.FUEL, **fl)
        o = sim32.run(lay, [0], [0], maxf=maxf); res.append(int(o['res'][0])); ok += o['res'][0] == 1
    return ok / len(S), np.bincount(res, minlength=18)


if __name__ == '__main__' and sys.argv[1:2] == ['states']:
    S = states()
    sp = np.hypot(S[:, 0], S[:, 1]); an = np.degrees(np.arctan2(S[:, 1], S[:, 0]))
    print('states', len(S), 'speed', sp.min(), sp.max(), 'ang', an.min(), an.max())
    np.save('../../_tmp/_tmp_states.npy', S)


def search(seed, secs, X=(1250.0, 700.0), d=-66.0):
    import time
    S = np.load('../../_tmp/_tmp_states.npy')[::4]
    rng = np.random.default_rng(seed); t0 = time.time(); best = 0
    while time.time() - t0 < secs:
        prm = dict(belt_len=float(rng.uniform(150, 350)), acc=float(rng.uniform(200, 600)), gap1=float(rng.uniform(20, 120)),
                   w1o=(float(rng.uniform(1300, 1650)), float(rng.uniform(420, 720))), gap2=float(rng.uniform(90, 250)),
                   w2o=(float(rng.uniform(1300, 1650)), float(rng.uniform(420, 720))), gl=float(rng.uniform(70, 200)))
        fl = fin_lay(X, d, **prm)
        pts = [np.array(w['p']) for w in fl['worm']] + [np.array(fl['G'])]
        if any(not (60 < p[0] < 1668 and 60 < p[1] < 700) for p in pts): continue
        if min(np.hypot(*(pts[i]-pts[j])) for i in range(5) for j in range(i+1, 5)) < 100: continue
        if np.hypot(*(np.array(prm['w1o'])-np.array(X))) < 120: continue
        f, bc = check(fl, X, S)
        if f >= best:
            best = f; print('%.2f' % f, json.dumps(prm), bc.tolist(), flush=True)


if __name__ == '__main__' and sys.argv[1:2] == ['search']:
    search(int(sys.argv[2]), float(sys.argv[3]))
