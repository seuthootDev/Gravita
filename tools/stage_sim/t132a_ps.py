import sys, time, numpy as np, sim33, t132a_lay as T
N1s = [4, 6, 8, 10]; N2s = list(range(25, 60, 2))
def wins(pu, Ls):
    P = np.array([(L, n1) for L in Ls for n1 in N1s])
    l = T.lay(pulsar=pu)
    b = sim33.run(l, P[:, 0] + 30, P[:, 0] + 30 + P[:, 1], L=0, maxf=1300)['board_f']  # L 무관: 출발 = frame 0, 펄서 위상으로 L 흉내
    return P, b
rng = np.random.default_rng(int(sys.argv[1])); t0 = time.time(); out = []
while time.time() - t0 < float(sys.argv[2]):
    p = (float(rng.uniform(200, 470)), float(rng.choice([rng.uniform(190, 262), rng.uniform(540, 640)])))
    on = round(float(rng.uniform(0.5, 1.5)), 2); off = round(float(rng.uniform(0.8, 2.5)), 2); per = int(round((on + off)*60))
    Ls = list(range(0, per, 3))
    # L = 펄서 위상 이동(출발 프레임 0 고정, 위상 = L/60): 엔진 출발 L과 같은 효과
    ok = []
    for L in Ls:
        pu = dict(p=p, on=on, off=off, phase=L/60.0)
        P = np.array([(n1, n2) for n1 in N1s for n2 in N2s])
        l = T.lay(G=T.G, pulsar=pu)
        b = sim33.run(l, np.full(len(P), 30), 30 + P[:, 0], maxf=1000)['board_f']
        st = np.where(b >= 0, b + 30, 1400)
        r = sim33.run(l, np.full(len(P), 30), 30 + P[:, 0], A2=st, B2=st + P[:, 1], maxf=1500)
        ok.append(int((r['res'] == 1).sum()))
    ok = np.array(ok); frac = (ok > 0).mean()
    pu0 = dict(p=p, on=on, off=off, phase=0.0, item='gravity_off')
    out.append((round(float(frac), 2), int(ok.sum()), p, on, off))
    print(out[-1], flush=True)
